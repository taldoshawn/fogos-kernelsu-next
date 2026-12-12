# Fogos KernelSU Next — experimental

Target: Moto G34 5G (fogos), LineageOS 24.0 build 20261205, Linux 5.4.302-moto-gfeec2c26a8e3.

This project is experimental. No compiled kernel or successful boot has been verified.

Upload only the supplied kernel.config into the repository root. Do not upload the original boot image, APatch backup or personal files. The workflow builds an Image artifact; it runs on a push changing kernel.config or manually through Actions. GitHub Actions consumes the account's available runner minutes.

After a successful build, download the artifact and verify SHA256SUMS. Locally use repack.py with the supplied original boot and built Image. Test the resulting unsigned boot image ONLY using fastboot boot from another USB host, not fastboot flash. Keep the APatch backup and original boot available. Do not modify vbmeta or slots. Bootloader acceptance and vendor module ABI compatibility are not guaranteed. The compiler is Android Clang r596125 (22.0.2), a different build identifier from the original. The KernelSU Next legacy revision is logged in the artifact.
