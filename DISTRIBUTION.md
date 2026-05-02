# PortoWrite Distribution Strategy

This document outlines the distribution channels, release process, and version management for PortoWrite.

## Release Channels

### Primary: GitHub Releases
- Automated builds via GitHub Actions on version tags
- Direct download of `PortoWrite-vX.Y.Z-windows.zip`
- Includes release notes and changelog
- URL: `https://github.com/yourusername/portowrite/releases`

### Secondary: Website Distribution
- Host on portowrite.com or documentation site
- Provide download links to latest version
- Include system requirements and installation instructions

### Tertiary: Package Managers (Future)
- Windows Chocolatey package
- Microsoft Store (if pursuing)
- Direct installer (.msi) via NSIS

## Versioning Scheme

Follow **Semantic Versioning** (SemVer): `MAJOR.MINOR.PATCH`

### Examples
- `1.0.0` — Initial stable release
- `1.1.0` — New features added (backward compatible)
- `1.1.1` — Bug fixes only
- `2.0.0` — Breaking changes or major redesign

### Version Format
```
v1.0.0 (git tag)
1.0.0 (executable filename)
```

## Release Process

### 1. Update Version Numbers
Update version in these files:
- `main.py`: `__version__ = "1.0.0"`
- `CHANGELOG.md`: Add release notes under new version heading
- `portowrite.spec`: Update version in metadata (optional)

### 2. Test Release Candidate
```bash
# Ensure all tests pass
python -m pytest

# Test executable build locally
pyinstaller portowrite.spec
.\dist\PortoWrite.exe

# Test key features on clean Windows machine if possible
```

### 3. Commit and Tag
```bash
git add main.py CHANGELOG.md  # Only version file changes
git commit -m "Release v1.0.0"

git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin main
git push origin v1.0.0
```

### 4. GitHub Actions Builds Automatically
- Triggered by git tag
- Creates `PortoWrite-v1.0.0-windows.zip`
- Uploads to GitHub Releases with changelog
- Available for ~30 days as artifact

### 5. Promote Release
- Update website downloads page
- Announce on social media/forums
- Update documentation if needed

## File Distribution Details

### Executable Package Structure
```
PortoWrite-v1.0.0-windows.zip
├── PortoWrite.exe           (~150-200 MB)
├── README.txt              (Quick start guide)
└── CHANGELOG.txt           (Release notes)
```

### Minimum System Requirements
- Windows 10 or later
- 2 GB RAM (4+ recommended)
- 500 MB free disk space
- .NET Framework 4.5+ (Windows 10 includes this)

### Optional: Advanced Installation
For users who want directory-based distribution (faster startup):
1. Edit `portowrite.spec` (comment out EXE, uncomment COLLECT)
2. Build: `pyinstaller portowrite.spec`
3. Distribute `dist/PortoWrite/` directory
4. Users can create shortcuts to `PortoWrite.exe` inside

## Maintenance Releases

### Patch Releases (1.0.1, 1.0.2, etc.)
- For bug fixes and security updates
- Released as needed on short notice
- Use same process: tag → build → release

### Minor Releases (1.1.0, 1.2.0)
- Quarterly or semi-annual cadence
- Include new features (backward compatible)
- Plan with at least 2-week notice

### Major Releases (2.0.0)
- Planned annually
- May include breaking changes
- Significant new architecture/features
- Extended testing period (beta, RC)

## Download Statistics and Support

### Tracking Downloads
GitHub provides automatic download counts in release page.
For website distribution, use analytics (Google Analytics, etc.).

### Support Channels
1. **Bug Reports:** GitHub Issues
2. **Feature Requests:** GitHub Discussions
3. **User Questions:** Email support or forums
4. **Documentation:** Embedded help or website

## Security Considerations

### Code Signing
For production releases, consider:
1. Sign executable with code signing certificate
   ```bash
   signtool sign /f certificate.pfx /p password /t http://timestamp.server /d "PortoWrite" dist\PortoWrite.exe
   ```
2. Verify signature in GitHub Actions
3. Build trust with security scanning (VirusTotal, etc.)

### Update Checking
Optional in-app update checking:
```python
def check_for_updates(current_version):
    response = requests.get('https://api.github.com/repos/user/portowrite/releases/latest')
    latest = response.json()
    latest_version = latest['tag_name'].lstrip('v')
    if version.parse(latest_version) > version.parse(current_version):
        return latest['download_url']
    return None
```

## Rollback Plan

If a release has critical bugs:

1. **Quick Hotfix:** Create patch release immediately (v1.0.1)
2. **Rollback:** Unpublish from main release, pin users to previous version in documentation
3. **Communication:** Issue alert with workarounds while fix is being prepared
4. **Post-Mortem:** Review what went wrong and improve testing

## Future Distribution Methods

### Windows Package Manager
```bash
# winget install portowrite
# Users can update with: winget upgrade portowrite
```

### Installer with Auto-Updates
- Use NSIS with auto-update capability
- Check for updates on startup
- Download and install in background

### AppX Package (Microsoft Store)
- Requires Windows 10/11
- Automatic updates via Store
- Larger audience but requires certification

## Monitoring and Feedback

### Crash Reporting
Optional: Include crash reporter that sends error logs
- Use Sentry, Bugsnag, or similar service
- Requires user consent (GDPR compliant)

### Feature Usage Analytics
Optional: Track which features users actively use
- Helps prioritize development
- Respect user privacy

### User Surveys
Periodic user surveys to guide roadmap:
- "What feature would you like next?"
- "How satisfied are you?"
- "What caused issues?"

## Checklist for Each Release

- [ ] All tests passing locally
- [ ] Code reviewed
- [ ] CHANGELOG.md updated
- [ ] Version number updated
- [ ] Executable built and tested
- [ ] Git tag created
- [ ] GitHub Actions workflow triggered
- [ ] Release notes prepared
- [ ] Website updated (if applicable)
- [ ] Users notified of release
- [ ] Monitor for critical issues during first 24h
- [ ] Be prepared to patch if major bugs found

## References

- [Semantic Versioning](https://semver.org/)
- [GitHub Releases Documentation](https://docs.github.com/en/repositories/releasing-projects-on-github)
- [PyInstaller Distribution](https://pyinstaller.org/en/stable/usage.html)
- [NSIS Installer Tutorials](https://nsis.sourceforge.io/Docs/)
