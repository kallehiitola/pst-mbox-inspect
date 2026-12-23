# `pst-mbox-inspect`

Fast, zero-dependency, 100% offline CLI utility to inspect Outlook `.pst` / `.ost`, `.mbox`, `.eml`, and Google Takeout `.zip` / `.tgz` email archives on macOS, Linux, and Windows.

No files leave your computer. Works with Python 3 standard library only.

## What it checks

- **Outlook `.pst` and `.ost` files:** Verifies the `!BDN` binary header, detects legacy ANSI (2 GB Outlook limit) vs Unicode (50 GB default Outlook limit), detects internal encoding, and reports Outlook size-limit health.
- **MBOX files (Google Takeout, Thunderbird, Apple Mail):** Streams multi-gigabyte files in constant memory to count messages, report date range, detect `X-Gmail-Labels`, and rank top sender domains.
- **Standalone `.eml` files:** Prints sender, recipient, date, subject, and attachment count.
- **Google Takeout `.zip` and `.tgz` containers:** Lists nested `.mbox`, `.pst`, and `.eml` files and uncompressed sizes without extracting gigabytes onto your SSD.

## Install

### macOS and Linux (Homebrew)

```sh
brew tap kallehiitola/evermail
brew install pst-mbox-inspect
```

### Direct download (any OS with Python 3)

```sh
git clone https://github.com/kallehiitola/pst-mbox-inspect.git
./pst-mbox-inspect/bin/pst-mbox-inspect archive.pst
```

## Usage

```sh
# Inspect an Outlook PST or OST file (checks 2 GB ANSI / 50 GB Unicode Outlook limit)
pst-mbox-inspect archive.pst

# Stream a large Google Takeout or Thunderbird MBOX file
pst-mbox-inspect "All mail Including Spam and Trash.mbox"

# Inspect a Google Takeout ZIP without extracting
pst-mbox-inspect takeout-2026.zip

# Machine-readable JSON output
pst-mbox-inspect --json archive.pst takeout.mbox
```

## Need full-text search, browser viewing, or AI search?

`pst-mbox-inspect` inspects archive health and metadata offline. When you need to open or search inside large archives without Outlook:

- **Free browser-local tools (no account):** Inspect [MBOX & Google Takeout](https://www.evermail.ai/tools/mbox-checker?utm_source=github-pst-mbox-inspect), [EML](https://www.evermail.ai/tools/eml-viewer?utm_source=github-pst-mbox-inspect), [OST](https://www.evermail.ai/tools/ost-checker?utm_source=github-pst-mbox-inspect), or [PST](https://www.evermail.ai/tools/pst-checker?utm_source=github-pst-mbox-inspect) files.
- **Full-text search & Claude MCP for large archives (up to 100 GB per file):** [Evermail](https://www.evermail.ai/guides/open-large-pst-file?utm_source=github-pst-mbox-inspect) processes PST, OST, MBOX, EML, MSG, and Google Takeout archives on EU Azure servers (with optional Zero-Access browser encryption and hosted MCP at `https://mcp.evermail.ai/mcp`).
- **Offline CLI conversion on Mac/Linux:** `brew install libpst && readpst -r -o out archive.pst` converts a PST to local MBOX folders for Apple Mail or Thunderbird.

## Guides

- [How to open a large PST file without Outlook](https://www.evermail.ai/guides/open-large-pst-file?utm_source=github-pst-mbox-inspect)
- [How to open a PST file on Mac without Outlook](https://www.evermail.ai/guides/open-pst-file-on-mac?utm_source=github-pst-mbox-inspect)
- [How to open and search a large MBOX file](https://www.evermail.ai/guides/open-large-mbox-file?utm_source=github-pst-mbox-inspect)
- [Convert PST to PDF online](https://www.evermail.ai/convert/pst-to-pdf?utm_source=github-pst-mbox-inspect): pick emails from an Outlook file and save up to 200 as one PDF
- [Convert MBOX to PDF online](https://www.evermail.ai/convert/mbox-to-pdf?utm_source=github-pst-mbox-inspect): the same for Gmail, Google Takeout, Thunderbird and Apple Mail files
- [Connect Claude to Gmail Takeout or Outlook PST via MCP](https://www.evermail.ai/guides/connect-ai-to-gmail-takeout-and-pst?utm_source=github-pst-mbox-inspect)
- [Technical reference: Outlook PST & OST size limits, orphaned OST recovery, and large Takeout MBOX](docs/outlook-pst-ost-limits-and-orphaned-ost.md)
- [How to open an orphaned Outlook OST file without Exchange](https://www.evermail.ai/guides/open-orphaned-ost-file-without-exchange?utm_source=github-pst-mbox-inspect)
- [Google Takeout email file too big to open](https://www.evermail.ai/guides/google-takeout-email-too-big-to-open?utm_source=github-pst-mbox-inspect)

## License

MIT — maintained by [Ludoitte Oy](https://www.evermail.ai/?utm_source=github-pst-mbox-inspect).
