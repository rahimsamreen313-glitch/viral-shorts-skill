# Making the pictures in Flow (bulk, 0 credits)

Tool: flow_agent_images (Flow MCP). One call per batch; it chunks requests at 20 scenes, matches each picture back
to its scene, moves the batch into one Flow collection and downloads ONE ZIP of originals. 9:16 for vertical.
Start every batch with flow_status (signed in, project open). Images cost 0 credits; never call flow_generate with
type video in this skill.

Rules (each one cost a round on the first three films):
- Storyboard first. Every picture is listed with its purpose before anything is generated.
- One batch per kind of reference: characters with their reference attached in one batch; cut-outs on green with
  NO reference in another. A reference picture leaks its background and props into cut-outs.
- Use `references` + `scene_references` so each character keeps its look across scenes.
- Never ask for text, signs with words, or numbers. Code draws them.
- After every batch: open a contact sheet of the downloads, check each picture against its prompt (identity,
  blank faces, pure green, pieces apart, nothing extra). Regenerate only the failures, in one batch.
- If a batch stops (the agent drew nothing, a download failed), read the tool's message to the user and ask;
  flow_download with `collection` fetches a stopped batch's pictures without generating anything.

## Style line

Write ONE style sentence from the study and put it at the start of every prompt in the batch. Proven:

- HeyHistorically-like (v6/v7, measured close): "Soft painterly 2D digital cartoon illustration for a funny animated
  history short: smooth soft brush shading with gentle grey gradients and soft highlights, medium-weight slightly
  uneven dark charcoal outlines, very few lines and very little detail, simple rounded shapes, warm soft light from
  the upper left, rich but soft saturated colours. Vertical 9:16."
- Bean people: "chubby BEAN-SHAPED cartoon person: soft white marshmallow figure, a big round white head sitting
  directly on a short pear-shaped body with NO neck, short stubby legs with round little feet, soft rubbery white
  arms with four-fingered mitten hands; clothes are painted onto the white body"
- Roblox-like: "Rendered like a cinematic Roblox animation in a modern game engine: realistic fabric, plastic and
  metal textures with fine detail, soft global illumination..."
- Countryball: "Flat 2D countryball cartoon in a simple vector style: flat colours, one subtle gradient for shading,
  a thick dark outline, a lumpy slightly flattened ball bottom with two small round lumps for feet, almost no
  texture, clean and minimal."

A style test is ONE batch: the same 3-4 subjects with and without the reference's frame attached, compared side by
side with the reference and measured with study.py's look numbers on the downloads.

## Templates (replace the parts in angle brackets)

**Parts sheet (route A):**
"<style line> A cut-out puppet PARTS SHEET of ONE <bean people line>: <who, clothes>. Drawn as FOUR SEPARATE PIECES
laid out apart with wide empty space between them, nothing touching: (1) the HEAD alone: the big round white head
<hat, hair, moustache>, with a completely BLANK face: NO eyes, NO eyebrows, NO mouth; (2) the BODY alone: the
pear-shaped body with its stubby legs and feet, NO head and NO arms; (3) the LEFT ARM alone, perfectly straight with no
bend at the elbow, from shoulder to mitten hand, SHORT: no longer than the body is tall from shoulder to hip;
(4) the RIGHT ARM alone, the same. Front view, same scale. Background: one flat solid bright pure
green colour (#00FF00) everywhere, edge to edge: no shadows, no ground, nothing else. No text, no letters, no
numbers, no writing anywhere."
A moustache is part of the head; check there is no mouth drawn under it.

**Empty place:** "<style line> <the place, seen straight on / at eye level, where people will stand, e.g. 'a long
plain wooden table across the lower third'>. The place is EMPTY: no people, no characters. No text..."
Ask for room where characters will go (a road crossing the lower half, open floor, steps).

**Prop on green:** "<style line> Only <thing, seen exactly from the side, facing right>, alone, centred, whole thing
visible. Background: one flat solid bright pure green (#00FF00)... No text..."

**Cut-out on green (route C, NO reference):** "<countryball line> One single countryball painted as the flag of
<country: describe the stripes and emblems exactly>, <hat or none>, alone, centred, the whole ball and its feet
visible. The ball has NO eyes, NO mouth and NO face of any kind: its front is just the flag. The background is ONE
flat solid bright pure green colour (#00FF00) filling the whole picture edge to edge: no map, no land, no sea, no
ground, no floor, no shadow, no gradient, nothing else at all. No text, no letters."

**Painted shot (still):** "<style line> <what the shot shows>. [All people are <bean people line>.] No text..."

**Repaint keeping the layout (texture or colour fix):** attach the picture as a reference named after it, and:
"Repaint the reference image called '<name>' as the same picture: keep exactly its composition, layout, horizon,
perspective and objects, each the same size and in the same place. Change ONLY the painting style, to <the look>.
Vertical 9:16. No text, no letters, no numbers." Batch at most ~9 references per request.

## After download

- Cut parts: `python3 <skill>/scripts/parts.py sheet.jpeg <film>/assets/parts <prefix>` (pieces, largest first,
  with each piece's box and white area in <prefix>.json). Identify head/body/arms by size and look.
- Arm metadata: `python3 <skill>/scripts/armkit.py <parts> <arm1> <arm2>` (for the rubber-hose rig; the r6 rig only
  needs the piece pictures).
- Props and cut-outs: `python3 <skill>/scripts/key.py in.jpeg out.png` (pure-green key, despill, crop).
- Faces: find the blank face area on each head (the widest white row in the lower half gives the centre and size)
  and write it into the character's "face.white" box.
