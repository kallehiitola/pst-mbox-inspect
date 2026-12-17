# Outlook PST & OST Size Limits, Orphaned OST Recovery, and Large Google Takeout MBOX Reference

Technical reference for IT administrators, eDiscovery teams, and developers inspecting legacy Outlook `.pst` / `.ost` and Google Takeout `.mbox` archives.

## 1. Outlook PST and OST Binary Formats & Default Size Limits

Microsoft Outlook stores local archives (`.pst`) and cached Exchange/Microsoft 365 replicas (`.ost`) in the Personal Folder File (PFF / `!BDN`) binary format. Running `pst-mbox-inspect archive.pst` or `pst-mbox-inspect archive.ost` reads the header bytes (offset `0x0000` magic `!BDN` and `wVer` at `0x000A`) in constant time without modifying the file:

| Format | `wVer` | Outlook versions | Default `WarnLargeFileSize` / `WarnFileSize` | Default `MaxLargeFileSize` / `MaxFileSize` |
|---|---|---|---|---|
| ANSI | `14` or `15` | Outlook 97 to 2002 (legacy) | `1,950,368,768` bytes (1.816 GB) | `2,075,149,312` bytes (1.933 GB) |
| Unicode | `23` or `36` | Outlook 2003 and 2007 | `19,456` MB (19 GB) | `20,480` MB (20 GB) |
| Unicode | `23` or `36` | Outlook 2010, 2013, 2016, 2019, 2021, Microsoft 365 | `48,640` MB (47.5 GB) | `51,200` MB (50 GB) |

Source: Microsoft Learn KB 832925 (`Configure the size limit for both .pst and .ost files in Outlook`).

### Windows Registry Keys (Microsoft 365 / Office 16.0)

- User path: `HKEY_CURRENT_USER\Software\Microsoft\Office\16.0\Outlook\PST`
- Group Policy path: `HKEY_CURRENT_USER\Software\Policies\Microsoft\Office\16.0\Outlook\PST`
- Values (DWORD, megabytes): `WarnLargeFileSize` and `MaxLargeFileSize` (keep at least a 5% gap between Warn and Max).
- Microsoft explicitly advises against raising Unicode limits far beyond 50 GB because Outlook indexing and stability degrade.

For step-by-step remediation options (compacting white space above 20%, moving older years out of Outlook, or keeping old archives searchable outside Outlook), see:
https://www.evermail.ai/guides/outlook-pst-ost-size-limit?utm_source=github-pst-mbox-inspect

## 2. Why Orphaned OST Files Refuse to Open in Outlook

Unlike `.pst` files, an `.ost` file is tied to the specific Exchange/Microsoft 365 mailbox profile that created it. Once an employee leaves, a mailbox is deleted, or an Exchange server is decommissioned, Classic Outlook refuses to mount the orphaned `.ost` file.

Recommended recovery checklist:

1. **Copy first, never edit in place.** Copy the `.ost` file from `AppData\Local\Microsoft\Outlook` before deleting the Windows profile or rebuilding the cache.
2. **Verify header health offline.** Run `pst-mbox-inspect orphaned.ost` (or use the zero-upload browser checker at https://www.evermail.ai/tools/ost-checker?utm_source=github-pst-mbox-inspect) to confirm `!BDN` magic bytes, ANSI vs Unicode version, and whether the file length matches the header EOF.
3. **Remember Cached Exchange Mode scope.** An `.ost` only holds messages Outlook synced locally (default 1, 3, or 12 months depending on disk size unless configured to All).
4. **Search and export without Exchange.** Upload the orphaned `.ost` directly to Evermail (EU Azure hosting, no separate file-size limit up to 100 GB per file) to browse, search, query via Claude MCP, or export to verified PST (up to 10 GB per PST), EML, CSV, or MBOX. Full guide:
   https://www.evermail.ai/guides/open-orphaned-ost-file-without-exchange?utm_source=github-pst-mbox-inspect

## 3. Handling Multi-Gigabyte Google Takeout & MBOX Exports

Google Takeout exports Gmail history as one or more sequential `.mbox` files packed inside `.zip` or `.tgz` archives. Plain text editors crash trying to load 20 GB+ files into RAM, and desktop clients (Thunderbird, Apple Mail) duplicate gigabytes onto your local SSD during import.

- **Offline streaming inspection (constant memory):**
  `pst-mbox-inspect "All mail Including Spam and Trash.mbox"` or `pst-mbox-inspect takeout.zip`
- **Zero-upload browser inspection (4 MB chunk streaming):**
  https://www.evermail.ai/tools/mbox-checker?utm_source=github-pst-mbox-inspect
- **Direct cloud search & Claude MCP without unzipping:**
  Upload `.zip`, `.tgz`, or `.mbox` files up to 100 GB per file directly to Evermail. Guide:
  https://www.evermail.ai/guides/google-takeout-email-too-big-to-open?utm_source=github-pst-mbox-inspect
