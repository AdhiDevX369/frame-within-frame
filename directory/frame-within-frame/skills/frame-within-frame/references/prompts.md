# Prompts

Two prompts do all the work: a style preamble that never changes, and one
outpaint prompt per scene. These are the ones the reference build (VESPERA)
used, unedited.

## The style preamble

Write it once. Paste it at the top of every prompt, word for word.

```
Cinematic night fashion editorial photograph for a luxury womenswear house.
Shot on 35mm motion picture film, Kodak Vision3 500T, anamorphic feel, deep inky
off-black shadows, warm tungsten practical light against cool blue-green
ambient, gentle halation on highlights, fine film grain, shallow depth of field,
photoreal skin and fabric texture. The model is a tall woman with a sleek low
dark bun and a calm, unsmiling expression. No text, no logos, no watermark, no
borders.
```

What each part buys you:

- **One film stock and one light recipe**: the scenes grade alike without any
  colour work afterwards.
- **One described person**: the same muse recurs in every scene, which makes
  five generations read as one campaign.
- **"No text, no logos"**: the model invents shop signs otherwise.

## The innermost scene

Plain text to image. Make the subject small and central with plenty of dark
around it, because the camera settles on it at the end and the closing copy
needs room.

```
<preamble>

Scene: a dark empty theatre stage seen straight on from the front edge of the
stage, wide 16:9 frame, symmetrical. A single hard white-gold spotlight from
above makes a circle on the black stage floor at the exact centre of the frame.
In the spotlight stands the model in a sculptural black silk-faille couture
gown with a long pooled train and a dramatic off-shoulder neckline, full figure
visible, small in the frame (about 45% of frame height), perfectly centred.
Behind her, heavy black velvet stage curtains fall in deep folds, barely lit.
Dust motes in the beam. Lots of darkness around her.
```

## The outpaint prompt

Attach the grey canvas from `place-inner.py` as the reference image.

```
<preamble>

This is an OUTPAINTING task. The attached image is a flat grey canvas with a
photograph in the exact centre. Keep the central photograph exactly where it
is, at exactly the same size, unchanged, and completely unobstructed: no
object, lamp, person, fabric or reflection crosses into or in front of it.
Replace all of the flat grey with new scene so the central photograph becomes
<WHAT THE OPENING IS>, whose edges coincide exactly with the edges of the
central photograph. <THE ROOM AROUND IT>. In the <left|right> third of the
frame <THE SUBJECT AND THE LOOK>. She does not overlap the central photograph.
No lettering anywhere. Same 16:9 framing, same camera height.
```

The four openings the reference build used:

| Scene | `<WHAT THE OPENING IS>` |
|---|---|
| Theatre | the view through the stage opening (proscenium arch) of a grand old theatre, seen from the middle of the stalls ... an ornate gilded proscenium frame wrapping tightly around it |
| Velvet salon | the view through a wide, perfectly rectangular double doorway with both doors thrown open |
| Atelier | the reflection inside a large antique landscape mirror with a carved, aged gilt frame hanging on the back wall, its glass edges coinciding exactly with the edges of the central photograph |
| Street | the view through the large single-pane shop window of an old stone atelier building, seen from across a narrow European street at night. The window's dark painted wooden frame wraps exactly around the edges of the central photograph |

## Results from the reference build

| Join | `corr` | Rerolls |
|---|---|---|
| theatre around stage | 0.991 | 0 |
| salon around theatre | 0.981 | 0 |
| atelier around salon | 0.983 | 1 (a brass lamp crossed the mirror) |
| street around atelier | 0.989 | 0 |

Six generations, about $0.34 in total.

## Anime style (ACL NEWS)

The same rules work for illustration. The ACL NEWS build used an anime
background-art preamble (in `style-preamble-anime`), the same outpaint prompt
with "painting" in place of "photograph", and an original recurring reporter
character. Every join landed at `corr` 0.983 to 0.992 with no rerolls.

## Matte prompt

For the recolour and text-behind-walls layers. Attach the finished scene.

```
Turn the attached anime painting into a flat segmentation matte. Keep exactly the
same composition, framing, geometry and object outlines, pixel for pixel; only
replace the colours. Paint <OCCLUDER> pure white (#FFFFFF). Paint <OBJECT> pure
red (#FF0000). Paint every other pixel pure black (#000000), including the whole
central rectangular picture. Flat solid colours only: no shading, no gradients,
no outlines, no texture, no anti-aliasing halos, no text.
```

Yellow (#FFFF00) marks a part that is both. See [layers.md](layers.md).
