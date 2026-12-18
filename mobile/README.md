# Mobile app (Flutter)

Downloads videos directly on the phone, with no backend. YouTube, Facebook and other sites, using yt-dlp on the phone (`youtubedl-android` through a `MethodChannel`).

## Setup

1. Install Flutter: https://docs.flutter.dev/get-started/install
2. Generate the platform folders (keeps the existing `lib/` and `pubspec.yaml`):

   ```powershell
   cd mobile
   flutter create . --project-name video_down_app --platforms android
   flutter pub get
   ```

3. Android permissions: in `android/app/src/main/AndroidManifest.xml`, add above `<application>`:

   ```xml
   <uses-permission android:name="android.permission.INTERNET"/>
   ```

   `gal` also needs `minSdkVersion 21` or higher (the Flutter default is fine).

4. Run on a device or emulator:

   ```powershell
   flutter run
   ```

## How it works

- `android/app/src/main/kotlin/.../MainActivity.kt` runs yt-dlp (with ffmpeg for merging) and reports progress to Dart over the `video_down/ytdlp` channel.
- The first download is slow while the bundled Python and yt-dlp unpack. Use "Update yt-dlp" in the app when a site stops working.
- Needs Android 7.0 (API 24) or newer. Android only; it won't run in Chrome or on Windows.
