HAPHONG x AEBT - WINDOWS IPA BUILDER

BAN NAY BUILD CHUC NANG STANDALONE APP ( --mode app ) CUA FILE ipa.py.
Khong chay chuc nang chen dylib/mod Discord.

YEU CAU:
1. Windows 10/11.
2. Tai GitHub CLI: https://cli.github.com/
3. Co tai khoan GitHub.
4. Tao mot repository GitHub moi, vi du HAPHONG-AEBT.
5. Dua TOAN BO noi dung thu muc nay len repository, giu nguyen duong dan:
   - ipa.py
   - .github/workflows/build-ipa.yml
   - START_WINDOWS.bat
6. Tren Windows mo CMD va chay:
   gh auth login
   Lam theo huong dan dang nhap.
7. Nhan dup START_WINDOWS.bat, nhap OWNER/REPO.
8. Script se kich hoat macOS runner, cho build va tai artifact vao output.

LUU Y:
- Windows khong tu bien dich iOS binary bang Xcode. GitHub Actions macOS runner lam viec bien dich.
- Ban can dua source len repository GitHub cua chinh minh.
- IPA tao ra la goi build chua ky phan phoi. Muon cai tren iPhone co the can ky/notarization/sideload theo cach phu hop.
- Cac nut switch trong giao dien Swift hien tai chi la giao dien, chua co logic tinh nang.
- File ipa.py goc duoc giu nguyen; workflow chi goi che do app.
- Neu build loi, xem log trong GitHub > Actions.
