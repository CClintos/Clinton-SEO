# Image optimising (optional tools)

The skill does not need these. Use them to resize and convert job photos before upload. Work on copies and keep the originals. Phone photos can carry GPS location in EXIF: **stripping EXIF and GPS is the default in both recipes below. Do not switch it off.**

## sharp (Node, Apache-2.0)
`npm install sharp` in a tools folder outside the client's site. sharp removes all metadata unless you call `keepMetadata()` or `withMetadata()`. Call `.rotate()` (no angle) so the photo is turned the right way before the EXIF orientation tag is dropped.

`optimise.js`:

```js
// node optimise.js input-folder output-folder
const sharp = require("sharp");
const fs = require("fs");
const path = require("path");
const [src, out] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
for (const f of fs.readdirSync(src).filter((n) => /\.(jpe?g|png)$/i.test(n))) {
  sharp(path.join(src, f))
    .rotate()
    .resize({ width: 1600, withoutEnlargement: true })
    .webp({ quality: 78 })
    .toFile(path.join(out, path.parse(f).name + ".webp"))
    .catch((e) => console.error(f, e.message));
}
```

## cwebp (libwebp, BSD-3-Clause)
No Node needed. cwebp copies no metadata unless asked (`-metadata none` is the default):

```
cwebp -q 78 -resize 1600 0 -metadata none input.jpg -o output.webp
```

`-resize 1600 0` also enlarges smaller images, so use it only on images wider than 1600. Whether cwebp applies the EXIF rotation is (unverified): look at each output, and rotate the source first if it is sideways.

`@squoosh/cli` is no longer maintained: do not build on it.

## Check the result
With exiftool (optional, external), this should list no GPS tags:

```
exiftool -a -G1 "-gps*" output.webp
```

## Creator and copyright fields (only if the client wants them)
Add after optimising, using the client's approved names:

```
exiftool -overwrite_original -XMP-dc:Creator="Business Name" -XMP-dc:Rights="(c) Business Name" output.webp
```

Images made with generative AI that go to Merchant Center must keep their IPTC `DigitalSourceType` tag. Do not run them through a metadata-stripping step without adding it back.

Record every published file in templates/media-rights-log.csv.
