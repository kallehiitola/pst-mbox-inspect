# Evermail MBOX Viewer (`pst-mbox-inspect`)

**Open, search and read multi-gigabyte MBOX files and Google Takeout ZIPs on Windows, macOS and Linux. Nothing is uploaded, nothing is imported, and your file is never changed.**

It also checks Outlook `.pst` and `.ost` files: does the file have a valid header, which format is it, and how close is it to Outlook's size limit.

One Python file, no dependencies, MIT licence. Made by [Evermail](https://www.evermail.ai/?utm_source=github-pst-mbox-inspect), the email archive search service from Finland.

## Open a large MBOX file

```sh
# List every email: number, date, sender, subject
pst-mbox-inspect --list "All mail Including Spam and Trash.mbox"

# Find emails with both words, or with an exact phrase
pst-mbox-inspect --search "invoice acme" mail.mbox
pst-mbox-inspect --search '"quarterly budget"' mail.mbox

# Narrow by sender and date
pst-mbox-inspect --from anna --since 2019-01-01 --until 2019-12-31 mail.mbox

# Read email number 5017, then save it with its attachments as an .eml file
pst-mbox-inspect --show 5017 mail.mbox
pst-mbox-inspect --save 5017 --out ~/Desktop mail.mbox
```

The file is read from start to end, one message at a time, so a mailbox far larger than your computer's memory opens. Search looks in the sender, recipients, subject, text and attachment names, and reads encoded and HTML-only emails as text. It does not look inside attached files.

## Open a Google Takeout ZIP without unpacking it

```sh
pst-mbox-inspect --search "boarding pass" takeout-20261223T090000Z-001.zip
```

The largest mailbox inside the `.zip` or `.tgz` is read straight from the archive. Run the tool with no options to see every mail file inside.

## Check an Outlook PST or OST file

```sh
pst-mbox-inspect archive.pst
```

You see whether the file has a valid Outlook header, whether it is the old ANSI format (2 GB limit) or Unicode (50 GB default limit), and how much room is left. This tool does **not** read the emails inside a PST or OST. For that:

- **To read the emails, with nothing to install:** open the file in [Evermail's free PST and OST viewer](https://www.evermail.ai/formats/pst?utm_source=github-pst-mbox-inspect). It reads the file inside your browser, on Windows, Mac or Linux, and shows the folders and emails. No Outlook, no account, no upload.
- **To search every email or convert the file:** [upload the PST to Evermail](https://www.evermail.ai/guides/open-large-pst-file?utm_source=github-pst-mbox-inspect). Files are processed in the EU.
- **On your own computer:** `readpst` from [libpst](https://www.five-ten-sg.com/libpst/) turns a PST into MBOX files, which this viewer then opens: `readpst -r -o out archive.pst`

## Install

**macOS and Linux (Homebrew)**

```sh
brew install kallehiitola/evermail/pst-mbox-inspect
```

**Windows, or without Homebrew.** You need [Python](https://www.python.org/downloads/) 3.9 or newer.

```sh
git clone https://github.com/kallehiitola/pst-mbox-inspect.git
python pst-mbox-inspect/bin/pst-mbox-inspect --list mail.mbox
```

## Which tool for which job

| You want to | Use |
|---|---|
| Find or read a few emails in a big MBOX or Takeout ZIP, offline | This viewer |
| Read a PST, OST or MBOX file in the browser, with no install and no upload | [Evermail's free viewer](https://www.evermail.ai/formats/pst?utm_source=github-pst-mbox-inspect) |
| Look inside an MBOX or Takeout ZIP in the browser, with no install | [Evermail's free MBOX inspector](https://www.evermail.ai/tools/mbox-checker?utm_source=github-pst-mbox-inspect) (the file stays on your computer) |
| Search years of PST, OST or MBOX mail again and again, or together with colleagues | [Evermail](https://www.evermail.ai/guides/open-large-mbox-file?utm_source=github-pst-mbox-inspect): upload once, search in the browser |
| Ask Claude about the mail in an old archive | [Evermail's MCP server](https://www.evermail.ai/guides/connect-ai-to-gmail-takeout-and-pst?utm_source=github-pst-mbox-inspect) |
| Move the mail into a mail program | Thunderbird or Apple Mail |

## For scripts

`--json` gives one JSON object per email with `--list` and `--search`, and one report per file without them.

```sh
pst-mbox-inspect --json --search invoice mail.mbox
pst-mbox-inspect --json archive.pst takeout.zip
```

## Guides

- [How to open and search a large MBOX file](https://www.evermail.ai/guides/open-large-mbox-file?utm_source=github-pst-mbox-inspect)
- [How to open a large PST file without Outlook](https://www.evermail.ai/guides/open-large-pst-file?utm_source=github-pst-mbox-inspect)
- [How to open a PST file on Mac without Outlook](https://www.evermail.ai/guides/open-pst-file-on-mac?utm_source=github-pst-mbox-inspect)
- [Google Takeout email too big to open](https://www.evermail.ai/guides/google-takeout-email-too-big-to-open?utm_source=github-pst-mbox-inspect)
- [Convert PST to PDF](https://www.evermail.ai/convert/pst-to-pdf?utm_source=github-pst-mbox-inspect) and [MBOX to PDF](https://www.evermail.ai/convert/mbox-to-pdf?utm_source=github-pst-mbox-inspect)
- [How to open an orphaned Outlook OST file without Exchange](https://www.evermail.ai/guides/open-orphaned-ost-file-without-exchange?utm_source=github-pst-mbox-inspect)
- [Outlook PST and OST size limits, and orphaned OST files](docs/outlook-pst-ost-limits-and-orphaned-ost.md)

## Licence

MIT. Maintained by Ludoitte Oy, the company behind Evermail.
