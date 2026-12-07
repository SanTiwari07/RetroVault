package org.retrovault.console

import android.content.Context
import android.os.SystemClock
import fi.iki.elonen.NanoHTTPD
import org.java_websocket.WebSocket
import org.java_websocket.handshake.ClientHandshake
import org.java_websocket.server.WebSocketServer
import java.net.*
import java.security.SecureRandom
import java.util.UUID
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit

/** Both listeners bind the selected private adapter. Only the host opens pairing. */
object PhonePad {
    private val clock get()=SystemClock.elapsedRealtime()
    private val random=SecureRandom()
    private var deadline=0L
    private var failures=0
    private var http:NanoHTTPD?=null
    private var ws:WebSocketServer?=null
    private var origin=""
    var pin="";private set
    val address get()=origin
    private data class Slot(val port:Int,var socket:WebSocket?=null,var expires:Long=0,val down:MutableSet<Int> = mutableSetOf())
    private val seats=mutableMapOf<String,Slot>()
    @Volatile var input:((Int,Int,Int)->Unit)?=null
    fun hasPrivateInterface():Boolean=runCatching{
        NetworkInterface.getNetworkInterfaces().toList().any{it.isUp && !it.isLoopback && !it.isPointToPoint && (it.name.startsWith("wlan")||it.name.startsWith("ap")||it.name.startsWith("swlan")||it.name.startsWith("eth")) && it.inetAddresses.toList().any{a->a is Inet4Address && a.isSiteLocalAddress}}
    }.getOrDefault(false)
    @Synchronized fun isRunning()=http!=null
    @Synchronized fun count()=seats.values.count {it.socket!=null}
    @Synchronized fun release(){for(s in seats.values)release(s)}
    private fun release(s:Slot){s.down.forEach{input?.invoke(s.port,it,1)};s.down.clear()}
    private val keys=listOf(19,20,21,22,96,97,99,100,108,109,102,103,104,105,106,107)
    @Synchronized fun open(c:Context):String{
        if(http==null){
            val ips=NetworkInterface.getNetworkInterfaces().toList().filter{it.isUp && !it.isLoopback && !it.isPointToPoint}.flatMap{n->n.inetAddresses.toList().map{n.name to it}}
            val ip=ips.firstOrNull{(n,a)->(n.startsWith("wlan")||n.startsWith("ap")||n.startsWith("swlan")||n.startsWith("eth")) && a is Inet4Address && a.isSiteLocalAddress}?.second?.hostAddress ?: error("Connect to Wi-Fi or enable a local hotspot.")
            val started=CountDownLatch(1)
            val socket=object:WebSocketServer(InetSocketAddress(ip,0),2){
                override fun onStart(){started.countDown()}
                override fun onError(conn:WebSocket?,e:Exception){if(conn==null)started.countDown()}
                override fun onOpen(conn:WebSocket,h:ClientHandshake){synchronized(this@PhonePad){
                    val token=h.resourceDescriptor.removePrefix("/input/")
                    val s=seats[token]
                    if(h.getFieldValue("Origin")!=origin || h.resourceDescriptor!="/input/$token" || s==null || s.socket!=null || clock>s.expires){conn.close(1008);return}
                    s.socket=conn;conn.setAttachment(token);conn.send("player "+(s.port+1))
                }}
                override fun onClose(conn:WebSocket,code:Int,reason:String,remote:Boolean){synchronized(this@PhonePad){
                    val s=seats[conn.getAttachment<String>()] ?: return
                    if(s.socket===conn){release(s);s.socket=null;s.expires=clock+30000}
                }}
                override fun onMessage(conn:WebSocket,msg:String){synchronized(this@PhonePad){
                    val s=seats[conn.getAttachment<String>()] ?: return
                    if(s.socket!==conn || msg.length>35){conn.close(1008);return}
                    if(msg=="ping"){conn.send("pong");return}
                    if(msg=="release"){release(s);return}
                    val parts=msg.split(" ");val key=parts.getOrNull(1)?.toIntOrNull()
                    if(parts.size!=2 || key !in keys.indices)return
                    val k=keys[key!!]
                    if(parts[0]=="d" && s.down.add(k))input?.invoke(s.port,k,0)
                    if(parts[0]=="u" && s.down.remove(k))input?.invoke(s.port,k,1)
                }}
            }
            val page=c.assets.open("pad.html").bufferedReader().use{it.readText()}
            socket.start()
            try{
                check(started.await(2,TimeUnit.SECONDS) && socket.port>0){"Controller transport unavailable"}
                val server=object:NanoHTTPD(ip,0){
                    override fun serve(req:IHTTPSession):Response{
                        if(req.headers["host"]!=origin.removePrefix("http://"))return newFixedLengthResponse(Response.Status.FORBIDDEN,"text/plain","Unexpected host")
                        if(req.method==Method.GET && req.uri=="/")return newFixedLengthResponse(page).apply{addHeader("Cache-Control","no-store");addHeader("Referrer-Policy","no-referrer")}
                        if(req.method==Method.POST && req.uri=="/pair" && req.headers["origin"]==origin){
                            synchronized(this@PhonePad){
                                seats.entries.removeAll{it.value.socket==null && clock>it.value.expires}
                                if(clock>deadline || failures>=8 || req.headers["x-retrovault-pin"]!=pin){
                                    failures++;return newFixedLengthResponse(Response.Status.FORBIDDEN,"text/plain","Check the host PIN or reopen pairing.")
                                }
                                val port=(0..3).firstOrNull{n->seats.values.none{it.port==n}} ?: return newFixedLengthResponse(Response.Status.CONFLICT,"text/plain","All four player slots are in use.")
                                val token=UUID.randomUUID().toString()
                                seats[token]=Slot(port,expires=clock+30000)
                                return newFixedLengthResponse(Response.Status.OK,"text/plain","ws://$ip:${socket.port}/input/$token").apply{addHeader("Cache-Control","no-store")}
                            }
                        }
                        return newFixedLengthResponse(Response.Status.NOT_FOUND,"text/plain","Unknown request")
                    }
                }
                server.start(3000,true);http=server;ws=socket;origin="http://$ip:${server.listeningPort}"
            }catch(e:Exception){socket.stop(500);throw e}
        }
        pin=(100000+random.nextInt(900000)).toString();deadline=clock+120000;failures=0
        return origin
    }
    fun close(){
        val servers=synchronized(this){release();seats.clear();val pair=http to ws;http=null;ws=null;origin="";deadline=0;pair}
        Thread{servers.first?.stop();servers.second?.stop(500)}.start()
    }
}
