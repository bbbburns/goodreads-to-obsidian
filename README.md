# goodreads-to-obsidian
Take a Goodreads CSV export and convert that into a series of markdown notes for Obsidian.

This works for me. I think it's ready to use. You can find my [blog post about it for some more background](https://bbbburns.com/blog/2023/06/converting-from-goodreads-to-obsidian/).

**Used this before December 2026?** Some of your ISBNs are probably wrong. See [Already used this? Check your notes](#already-used-this-check-your-notes).

- [Who is this for?](#who-is-this-for)
- [How do I do this?](#how-do-i-do-this)
- [Running the python file](#running-the-python-file)
- [Setting up Obsidian](#setting-up-obsidian)
- [Already used this? Check your notes](#already-used-this-check-your-notes)
- [Questions](#questions)

## Who is this for?
For those who want to migrate all of their existing Goodreads book data to individual markdown files in Obsidian. Then you plan to stop adding new books to Goodreads.

## How do I do this?
1. Optionally, prepare your Vault with a book template. See [Obsidian Book Template](#obsidian-book-template).
2. Optionally, build a books dashboard with dataview. See [Obsidian Library Dashboard](#obsidian-library-dashboard).
3. Login to Goodreads.
4. Export your books to CSV under My Books (think of sample book format)
5. Run `csv-to-md.py`
6. Take all of these .md files and copy them to your Obsidian vault. :tada:
7. Add new books with this other great plugin [Obsidian Book Search](https://github.com/anpigon/obsidian-book-search-plugin)

## Running the python file

I wrote this with python 3.10. You will have better results if you use a similar or newer version. There's nothing else to install.

Usage:

```bash
user@host$ python3 csv-to-md.py -h
usage: csv-to-md.py [-h] [--template TEMPLATE] [--out OUT] [--sub_len SUB_LEN] [--dry] [--alias] csv

positional arguments:
  csv                  Goodreads CSV export file to import

options:
  -h, --help           show this help message and exit
  --template TEMPLATE  Book Markdown template file with $variables. Uses book.md.Template by default.
  --out OUT            Output directory. Uses current dir as default.
  --sub_len SUB_LEN    Subtitle length for file name. 0 = none (default). a = ALL subtitle words. 1+ = num words long. c = custom
  --dry                If passed, perform a dry run and skip the file write steps.
  --alias              Add the base title as frontmatter alias when subtitle exists.
```

Here's an example of how I use this to do a dry run, looking at the output to make sure it's correct before writing a file:

```bash
python3 csv-to-md.py /home/user/Downloads/goodreads_library_export.csv --template book.md.Template --out /tmp/books --sub_len c --alias --dry
```

That allows me to take in the CSV export file from a Downloads folder, use the specified template that's in this repo, and place the files into /tmp/books.

The option for `--sub_len c` lets me take very long subtitles and decide which ones should be dropped from the output file names or included. You can also decide this with other values of sub_len.

If two different books end up with the same file name because their subtitles were dropped, the later one gets its full subtitle in the file name. Second copies of the same book are skipped. The script lists everything it skipped at the end.

The option to `--alias` populates the value of the frontmatter `aliases:` key with the short title name. This is great for Obsidian if you want the book to have the full title, but link to it by the short name.

The final option is `--dry` which turns off the file write operations and just dumps output to the console.

The script puts quotes around text values in the frontmatter, so a title with a colon or an ISBN with a leading zero survives in Obsidian. If you write your own `--template`, don't put quotes around the `$variables` in its frontmatter.

Goodreads doesn't export the date you started a book. `date_start` is the date you added it, or blank if the book is on your `to-read` shelf or was added after you finished it.

## Setting up Obsidian

### Obsidian Book Template

This is a helpful template for your Obsidian if you are using Templater and want to merge what I have here with the Obsidian Book Search plugin. I copy this to my Templates directory as a file called BookTemplate.md. Then I setup Templater and the Obsidian Book Search plugin to use this template. NOTE: This template is DIFFERENT than the one the Python script uses. This template here is for Obsidian.

```
---
tags:
  - book
  - media
publish: false
title: <%=JSON.stringify(book.title || '')%>
aliases:
series_name: 
series_num: 
author: [{{author}}]
status: 
isbn: "{{isbn10}}"
isbn13: "{{isbn13}}"
category: [{{category}}]
rating:
read_count:
binding:
num_pages: {{totalPage}}
pub_date: {{publishDate}}
cover: {{coverURL}}
date_add: <% tp.date.now("YYYY-MM-DD") %>
date_start:
date_end:
created: <% tp.file.creation_date() %>
modified:
---
# {{title}}

## Description

{{description}}

## Review
```

The title and the ISBNs are written that way on purpose:

- **Title:** a colon or a double quote in a title would otherwise break all of the properties in the note.
- **ISBNs:** without quotes, Obsidian treats an ISBN as a number and drops its leading zeros the next time you edit any property of the note.

Also make sure the `isbn` and `isbn13` property types in Obsidian are Text (click the icon beside the property, then Property type). If `isbn` is a Number, Obsidian blanks ISBNs that end in X.

### Obsidian Library Dashboard

The dataview is where all of this comes together. Here's where you can see all of your shelves and the list of all your books. This is entirely inspired by the Obsidan Book Search plugin and I've modified it some. I copy this to my _dataview folder as a file called Library.md This query has also been modified to handle the flattened series.

````
# 📚 Library

## Currently Reading

```dataview
TABLE WITHOUT ID
	file.link as Book,
	date_start as Started
FROM  #book
WHERE 
	status = "currently-reading" 
	AND !contains(file.path, "Templates")
SORT date_start DESC
```

## To Read

```dataview
TABLE WITHOUT ID
	file.link as Book,
	date_add as Added
FROM  #book
WHERE 
	status = "to-read" 
	AND !contains(file.path, "Templates")
SORT date_add DESC
```

## All Books

```dataview
TABLE WITHOUT ID
	status as Status,
	"![|60](" + cover + ")" as Cover,
	link(file.link, title) as Title,
	author as Author,
	series_name + " " + series_num as Series
FROM #book
WHERE !contains(file.path, "Templates")
SORT status ASC, file.ctime DESC
```
````

## Already used this? Check your notes

Older versions of these scripts, and the older Obsidian Book Template in this README, could damage your book notes. I found this in my own vault in December 2026: 275 of my book notes had a wrong ISBN. The scripts and the template are fixed now, but your existing notes need a repair.

| What you see | Who it affects | How to fix it |
|---|---|---|
| ISBN is missing its leading zeros | Anyone. Obsidian does this when the ISBN has no quotes. | [Repair the ISBNs](#repair-the-isbns) |
| ISBN is missing the X at the end | Anyone who ran `csv-to-md.py` | [Repair the ISBNs](#repair-the-isbns) |
| ISBN is a completely different number | Anyone who ran `flatten-series.py` | [Repair the ISBNs](#repair-the-isbns) |
| "Type mismatch, expected text" on an ISBN | Anyone | [Repair the ISBNs](#repair-the-isbns) |
| Invalid properties on books with a colon in the title | Anyone who ran `csv-to-md.py` from July 2025 on, or used the Obsidian Book Template | Put quotes around the title: `title: "Badass: Making Users Awesome"` |
| Tags show up as one tag, `book, media` | Anyone who ran `csv-to-md.py`, or used the Obsidian Book Template | Make it a list, as in the template above |
| Series is nested under `series:` | Anyone who ran `csv-to-md.py` before July 2025 | [Flatten the series](#flatten-the-series) |

If you only just imported and haven't changed your notes yet, it's easier to run the new `csv-to-md.py` again into an empty folder and replace them.

If you use the Obsidian Book Template, update your copy too. Otherwise new books will have the same problems.

If something doesn't look right, please [open an issue](https://github.com/bbbburns/goodreads-to-obsidian/issues).

### Repair the ISBNs

An ISBN-13 wasn't damaged by any of this, and the right ISBN-10 can be worked out from it. That's what `repair-isbn.py` does.

1. Let Obsidian finish syncing, then close it.
2. Make a backup of your Vault.
3. See what would change. This doesn't write anything: `python3 repair-isbn.py /path/to/books`
4. Make the changes: `python3 repair-isbn.py /path/to/books --write`

It only changes the `isbn` and `isbn13` lines. It puts quotes around them, so Obsidian treats them as text. It never fills in an ISBN that is blank, and it lists any ISBN it can't explain and leaves that value alone.

### Flatten the series

Notes from before July 2025 have a nested series, which Obsidian doesn't support well:

```
series:
  series_name:
  series_num:
```

The new format is flat:

```
series_name:
series_num:
```

To convert your old notes:

1. Let Obsidian finish syncing, then close it.
2. Make a backup of your Vault.
3. Copy all of your book notes into some temporary directory.
4. Run `python3 flatten-series.py` and enter the location of that directory. It only changes the series lines.
5. Look at the modified notes. If you're happy with them, copy them back over the ones in your Vault.

If you'd rather keep the nested properties, use this for series in the `All Books` query of the dashboard:

```
series.series_name + " " + series.series_num as Series
```

## Questions

### Why would I want this?
If you're planning to do all future book reviews in a private Obsidian vault, but have a bunch of book `read` data that you want to bring with you.

### What happens to my data in Goodreads?
Nothing, unless you choose to take some action. This is just a simple data converter.

### What about new books that I read and log into Goodreads?
You could use another great plugin [Goodsidian](https://github.com/selfire1/goodsidian) to add new books directly to Obsidian. This script won't do that.

### What if I want to keep using Goodreads?
Then this script is probably not for you. However, there are some solutions that do that! Like [Goodsidian](https://github.com/selfire1/goodsidian) - which takes updates from your feeds of active Goodreads use and puts those into Obsidian. That wasn't what I wanted!
