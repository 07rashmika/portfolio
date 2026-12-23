# Shelf artwork

The cabinet, books, plant and candle are pictures rendered with [Blender](https://www.blender.org) (Cycles). You only
need this folder to change how they look; the site itself just uses the images in `public/images/shelf/`.

```bash
python3 art/fetch_assets.py /tmp/assets                # models and textures, ~200 MB
blender -b --factory-startup -P art/render.py -- /tmp/assets /tmp/render 0.4 cabinet-wide spine:navy   # quick preview
blender -b --factory-startup -P art/render.py -- /tmp/assets /tmp/render 1 cabinet-wide cabinet-tall plant candle \
  book-stack {spine,cover}:{oxblood,forest,navy,ochre,plum,teal,tan,red}
art/export.sh /tmp/render                              # PNG → WebP, needs ImageMagick
```

Made with Blender 4.5 LTS. `wall.webp` and `paper.webp` are plain tiling textures and aren't made by these scripts.

If you change the cabinet's dimensions in `render.py`, update the matching numbers in the "Bookshelf" part of
`app/globals.css`: they are the same measurements divided by the tallest book's height (0.24 m).

## Credits

From [Poly Haven](https://polyhaven.com), all CC0 (free to use, no attribution required): `potted_plant_02`,
`brass_candleholders`, `wood_table_001`, `leather_white`, `beige_wall_001`, `brown_photostudio_02`.
