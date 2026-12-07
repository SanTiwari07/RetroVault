# Keep Android entry points and RetroVault runtime components
-keep class org.retrovault.console.Shelf { *; }
-keep class org.retrovault.console.GameActivity { *; }
-keep class org.retrovault.console.PhonePad { *; }
-keep class org.retrovault.console.Storage { *; }
-keep class org.retrovault.console.Vault { *; }
-keep class org.retrovault.console.CatalogSearch { *; }
-keep class org.retrovault.console.GameDoctor { *; }
-keep class org.retrovault.console.Passport { *; }

# Keep LibretroDroid JNI classes, methods, and native callbacks intact
-keep class com.swordfish.libretrodroid.** { *; }
-keepclasseswithmembernames,includedescriptorclasses class * {
    native <methods>;
}

# Keep PhonePad embedded HTTP + WebSocket + QR libraries
-keep class fi.iki.elonen.** { *; }
-keep class org.nanohttpd.** { *; }
-keep class org.java_websocket.** { *; }
-keep class com.google.zxing.** { *; }

# Silence benign optional server/logging references
-dontwarn org.slf4j.**
-dontwarn javax.naming.**
-dontwarn javax.net.ssl.**
-dontwarn java.awt.**
