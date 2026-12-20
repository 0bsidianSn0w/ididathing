# ididathing

My apps for jailbroken Kindles, as a repository for KPM, the Kindle's package manager.

- [Jellied Eel](https://github.com/0bsidianSn0w/Jellied-eel): music and audiobooks from your own server or files.
- [Liberations](https://github.com/0bsidianSn0w/liberations): borrow library books and read them on your Kindle.
- Elver: your Calibre-Web NextGen library, synced with the Kindle's own reader.
- [Kelpie](https://github.com/0bsidianSn0w/Kelpie): KUAL extensions and scriptlets in one launcher, with scriptlets kept out of
  the library if you like.

## Install

Over SSH, or in kterm on the Kindle:

```sh
/var/local/kmc/bin/kpm add-repo https://0bsidiansn0w.github.io/ididathing/manifest.v2.json
/var/local/kmc/bin/kpm update
/var/local/kmc/bin/kpm install jellied-eel
/var/local/kmc/bin/kpm install liberations
/var/local/kmc/bin/kpm install elver
/var/local/kmc/bin/kpm install kelpie
```

## Release an app

Build its `.kpkg` with a higher version than last time, then:

```sh
./publish.py ../app/dist/app_1.2.3.kpkg
./publish.py --push
```

The first adds it to the website in `site/`, to look over. The second puts that online. A new app is added the
same way; its details come from the package. To link its code from the web page, add it to `CODE` in `publish.py`.

## Licence

[MIT](LICENSE), for the tools here. Each app has its own licence.
