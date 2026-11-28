APOLLO AI - KIVY ANDROID STARTER

IMPORTANT:
1. This project creates an Android APK shell with a Kivy interface.
2. Your existing Flask Python backend must be deployed separately on a public HTTPS host.
3. Open main.py and replace:
   https://YOUR-APOLLO-BACKEND.example.com
   with your real HTTPS backend URL (no trailing slash).
4. Do not put your OpenAI API key inside this Android project. Keep it on the Flask server.
5. The APK cannot connect to http://127.0.0.1:5000 on your phone once installed unless the backend is actually running locally. Use a deployed HTTPS address.

PHONE BUILD ROUTE:
- Upload this folder to a GitHub repository using your phone browser.
- Keep .github/workflows/build-apk.yml in the repository.
- Open the repository's Actions tab and run "Build Apollo AI APK".
- When the workflow succeeds, open its run and download the "Apollo-AI-debug-APK" artifact.
- Extract the downloaded artifact ZIP and install the APK on Android.

This is a starter UI. Admin dashboard, voice input, production security and app signing can be added after the first APK works.
