# Windows Build Notes

## Prerequisites
- .NET 8 SDK
- Windows SDK
- Microsoft Visual Studio Build Tools (C++ workload)
- Microsoft Edge WebView2 runtime
- Code-signing certificate (PFX file) installed or accessible
- Python 3.11 + required Python packages

## Main script
- Script: `automation/package_windows.ps1`
- Purpose: build and sign the Windows desktop app.

## Typical build steps (özet)
1. Geliştirme makinesine .NET 8, Windows SDK, WebView2 ve VS Build Tools kur.
2. Python sanal ortamını oluştur, bağımlılıkları yükle.
3. `package_windows.ps1` scriptini uygun parametrelerle çalıştır:
   - PFX sertifika yolu
   - PFX şifresi (env değişkeninden)
   - Configuration (Debug/Release)
   - Output klasörü
4. Çıktı installer/EXE dosyasını temiz bir Windows VM üzerinde test et.
5. SmartScreen ve imza bilgilerini kontrol et.

## Notes
- PFX ve şifre repo'da veya ChatGPT Project'te tutulmaz.
- CI/CD'de bu script otomatik tetiklenebilir.