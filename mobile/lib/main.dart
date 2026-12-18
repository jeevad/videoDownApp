import 'dart:io';

import 'package:flutter/material.dart';
import 'package:gal/gal.dart';
import 'package:flutter/services.dart';

void main() => runApp(const VideoDownApp());

class VideoDownApp extends StatelessWidget {
  const VideoDownApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Video Down',
      theme: ThemeData(colorSchemeSeed: Colors.indigo, useMaterial3: true),
      home: const HomePage(),
    );
  }
}

class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  final _urlController = TextEditingController();
  static const _channel = MethodChannel('video_down/ytdlp');

  bool _busy = false;
  double? _progress;
  String _status = 'Paste a YouTube or Facebook link and tap Download.';

  @override
  void initState() {
    super.initState();
    _channel.setMethodCallHandler((call) async {
      if (call.method == 'progress' && mounted) {
        final percent = (call.arguments as num).toDouble();
        setState(() => _progress = percent >= 0 ? percent / 100 : null);
      }
    });
  }

  @override
  void dispose() {
    _urlController.dispose();
    super.dispose();
  }

  Future<void> _download() async {
    final url = _urlController.text.trim();
    if (url.isEmpty) return;

    setState(() {
      _busy = true;
      _progress = null;
      _status = 'Downloading... (the first run takes longer while yt-dlp sets up)';
    });

    String? path;
    try {
      final result = await _channel.invokeMapMethod<String, String>(
        'download',
        {'url': url},
      );
      path = result!['path'];
      await Gal.putVideo(path!);
      setState(() => _status = 'Saved to your gallery: ${result['title']}');
    } on PlatformException catch (e) {
      setState(() => _status = 'Failed: ${e.message}');
    } catch (e) {
      setState(() => _status = 'Failed: $e');
    } finally {
      if (path != null) {
        final file = File(path);
        if (await file.exists()) await file.delete();
      }
      setState(() {
        _busy = false;
        _progress = null;
      });
    }
  }

  Future<void> _updateYtDlp() async {
    setState(() {
      _busy = true;
      _status = 'Updating yt-dlp...';
    });
    try {
      final status = await _channel.invokeMethod<String>('update');
      setState(() => _status = 'yt-dlp update: ${status ?? 'done'}');
    } on PlatformException catch (e) {
      setState(() => _status = 'Update failed: ${e.message}');
    } finally {
      setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Video Down')),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            TextField(
              controller: _urlController,
              enabled: !_busy,
              keyboardType: TextInputType.url,
              decoration: const InputDecoration(
                labelText: 'Video URL',
                border: OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 16),
            FilledButton(
              onPressed: _busy ? null : _download,
              child: const Text('Download'),
            ),
            TextButton(
              onPressed: _busy ? null : _updateYtDlp,
              child: const Text('Update yt-dlp'),
            ),
            const SizedBox(height: 16),
            if (_busy) LinearProgressIndicator(value: _progress),
            const SizedBox(height: 12),
            Text(_status),
          ],
        ),
      ),
    );
  }
}
