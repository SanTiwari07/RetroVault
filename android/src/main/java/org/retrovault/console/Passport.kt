package org.retrovault.console

import android.content.Context
import android.net.Uri
import org.json.JSONObject
import java.io.File
import java.util.zip.ZipEntry
import java.util.zip.ZipInputStream
import java.util.zip.ZipOutputStream

object Passport {
    private val savePath=Regex("saves/[a-f0-9]{64}/(battery\\.sav|state-v1)")
    private val prefKey=Regex("(wasd|fav[a-f0-9]{64}|last[a-f0-9]{64}|hoursMs)")
    private const val VERSION="RetroVault-0.2-libretrodroid-0.13.2"
    fun export(c:Context,uri:Uri){
        val prefs=c.getSharedPreferences("shelf",0).all.filterKeys{prefKey.matches(it)}
        ZipOutputStream(requireNotNull(c.contentResolver.openOutputStream(uri,"wt"))).use{z->
            fun put(name:String,data:ByteArray){z.putNextEntry(ZipEntry(name));z.write(data);z.closeEntry()}
            put("manifest.json",JSONObject().put("version",1).put("stateBuild",VERSION).put("preferences",JSONObject(prefs)).toString().toByteArray())
            File(c.filesDir,"saves").walkTopDown().filter{it.isFile}.forEach{
                val path=it.relativeTo(c.filesDir).invariantSeparatorsPath;if(savePath.matches(path))put(path,it.readBytes())
            }
        }
    }
    fun restore(c:Context,uri:Uri):String{
        val tmp=File.createTempFile("passport-",null,c.cacheDir).let{it.delete();it.mkdirs();it}
        try{
            var total=0L;val names=mutableSetOf<String>()
            ZipInputStream(requireNotNull(c.contentResolver.openInputStream(uri))).use{z->
                while(true){
                    val e=z.nextEntry?:break;val name=e.name
                    require((name=="manifest.json"||savePath.matches(name)) && names.add(name) && names.size<5000){"Invalid passport entry"}
                    val f=File(tmp,name);f.parentFile?.mkdirs()
                    f.outputStream().use{out->val buf=ByteArray(16384);var size=0L;while(true){val n=z.read(buf);if(n<0)break;size+=n;total+=n;require(size<=32L*1024*1024 && total<=256L*1024*1024){"Passport exceeds limits"};out.write(buf,0,n)}}
                }
            }
            val manifest=JSONObject(File(tmp,"manifest.json").readText());require(manifest.getInt("version")==1)
            val stamp=System.currentTimeMillis();var recovered=0;var conflicts=0
            for(name in names.filter{savePath.matches(it)}){
                val source=File(tmp,name);val dest=File(c.filesDir,name)
                val incompatible=name.endsWith("state-v1") && manifest.optString("stateBuild")!=VERSION
                if(dest.exists() && source.readBytes().contentEquals(dest.readBytes()))continue
                val path=if(dest.exists() || incompatible){conflicts++;File(c.filesDir,"recovery/$stamp/$name")}else dest
                path.parentFile?.mkdirs();check(source.renameTo(path));recovered++
            }
            val prefs=c.getSharedPreferences("shelf",0);val edit=prefs.edit()
            val data=manifest.getJSONObject("preferences")
            for(key in data.keys())if(prefKey.matches(key) && !prefs.contains(key))when(val v=data.get(key)){is Number->if(key.startsWith("last")||key=="hoursMs")edit.putLong(key,v.toLong());is Boolean->if(key=="wasd"||key.startsWith("fav"))edit.putBoolean(key,v)}
            edit.apply();return "Recovered $recovered files. $conflicts conflicting or version-specific files kept separately."
        }finally{tmp.deleteRecursively()}
    }
}
