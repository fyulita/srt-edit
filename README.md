# srt-edit

A simple tool to edit .srt subtitles from the command line.

## What does *srt-edit* do?

* It can shift subtitles time.
* It can remove formatting from subtitles.

## How do I use it?

If you want to, for example, shift `The_Shining_1980.en.srt` subtitles forward by 500 milliseconds then use the `-s` or `--shift` flag:

```
srt-edit -s 500 The_Shining_1980.en.srt
```

If you want to shift backwards by 1 second then run:

```
srt-edit -s -1000 The_Shining_1980.en.srt
```

As you can see, the time has to be in milliseconds. If you want to clear formatting just add the `-c` or `--clear-format` flag:

```
srt-edit --clear-format The_Shining_1980.en.srt
```

You can also combine both operations:

```
srt-edit -s 500 --clear-format The_Shining_1980.en.srt
```

## Behavior notes

*srt-edit* edits the input file in place and saves a backup with the `.original.srt` ending.

It is fairly tolerant of messy `.srt` files:

* It preserves blocks even if the cue number is missing or there are extra lines around the timestamp.
* It accepts spacing variations around the `-->` separator.
* When clearing formatting, it removes common HTML-style tags (`<b>`, `<i>`, `<u>`, `<font>`) and common override tags such as `{\an8}`.

If a negative shift would move one or more subtitles before `00:00:00,000`, the script warns you before changing anything. You can then:

* continue and remove the affected subtitle blocks, or
* abort and leave the file untouched.
