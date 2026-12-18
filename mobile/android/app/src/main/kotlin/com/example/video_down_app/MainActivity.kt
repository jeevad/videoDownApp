package com.example.video_down_app

import com.yausername.ffmpeg.FFmpeg
import com.yausername.youtubedl_android.YoutubeDL
import com.yausername.youtubedl_android.YoutubeDLRequest
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodCall
import io.flutter.plugin.common.MethodChannel
import java.io.File
import java.util.UUID
import java.util.concurrent.Executors

class MainActivity : FlutterActivity() {
    private val executor = Executors.newSingleThreadExecutor()
    private lateinit var channel: MethodChannel
    private var initialized = false

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        channel = MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "video_down/ytdlp")
        channel.setMethodCallHandler { call, result ->
            when (call.method) {
                "download" -> download(call, result)
                "update" -> update(result)
                else -> result.notImplemented()
            }
        }
    }

    // Must run on the worker thread: unpacks python + ffmpeg on first use.
    private fun ensureInit() {
        if (initialized) return
        YoutubeDL.getInstance().init(applicationContext)
        FFmpeg.getInstance().init(applicationContext)
        initialized = true
    }

    private fun download(call: MethodCall, result: MethodChannel.Result) {
        val url = call.argument<String>("url")
        if (url.isNullOrBlank()) {
            result.error("bad_args", "url is required", null)
            return
        }
        executor.execute {
            try {
                ensureInit()
                val dir = File(cacheDir, "downloads/${UUID.randomUUID()}").apply { mkdirs() }
                val request = YoutubeDLRequest(url).apply {
                    addOption("--no-playlist")
                    addOption("-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b")
                    addOption("--merge-output-format", "mp4")
                    addOption("--windows-filenames")
                    addOption("-o", "${dir.absolutePath}/%(title).80s.%(ext)s")
                }
                YoutubeDL.getInstance().execute(request, UUID.randomUUID().toString()) { progress, _, _ ->
                    runOnUiThread { channel.invokeMethod("progress", progress.toDouble()) }
                }
                val file = dir.listFiles { f -> f.isFile && !f.name.endsWith(".part") }
                    ?.maxByOrNull { it.length() }
                if (file == null) {
                    runOnUiThread { result.error("no_file", "Download finished but no file was found", null) }
                } else {
                    runOnUiThread { result.success(mapOf("path" to file.absolutePath, "title" to file.nameWithoutExtension)) }
                }
            } catch (e: Throwable) {
                runOnUiThread { result.error("download_failed", e.message ?: e.toString(), null) }
            }
        }
    }

    private fun update(result: MethodChannel.Result) {
        executor.execute {
            try {
                ensureInit()
                val status = YoutubeDL.getInstance().updateYoutubeDL(applicationContext, YoutubeDL.UpdateChannel.STABLE)
                runOnUiThread { result.success(status?.name) }
            } catch (e: Throwable) {
                runOnUiThread { result.error("update_failed", e.message ?: e.toString(), null) }
            }
        }
    }
}
