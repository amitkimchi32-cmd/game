CATALYST
To play: open "dist/Catalyst.html" in Chrome, Edge or Firefox on a computer. It is one file and works offline.

index.html      the game (built file)
src.html        the game code, edit this one
tools/          people.py + cast.py bake the characters, build.py puts them into index.html
Characters are based on MakeHuman body, eye and rig data, released as CC0 (public domain).

Island and movement update
Open index.html in a WebGL browser. Three.js r128 is bundled in the game.
The original web fonts are optional. See tools/three-LICENSE.txt.
Edit src.html, then rebuild from this folder with Python 3 and Pillow:
python3 tools/build.py people people/brown_eye.png

M opens the terrain map. Gold paths link the waylamps. The red arrow shows
the camera direction. The high trail winds up to the
Ninth Lamp and can be walked. Climbing straight up is still possible.
WASD moves, either Shift sprints, Space jumps, holding Space glides on
descent. C rolls on the ground, and so does
Left Ctrl while sprinting. Otherwise Left Ctrl crouches and stands up again:
crouched you are slower, and enemies notice you from half as far. Steep climbs consume stamina.


Magic, destruction and interface update
Each of the seventeen schools has its own casting moves, spell effects and sounds.
E spells and Q ultimates break old ruins, trees and rocks. Some ultimates
also crater or raise the ground. Houses, lamps and villagers are not affected.
Everything grows back when you rest at a lamp. Tab, M or Esc opens the menu:
Map, Mage, Spells, Settings and Controls.

Mixing update
There are 17 elements. Keys 1 to 5 queue them, up to five once every rune lamp
is lit. F casts the mix ahead (hold it to aim, or to keep a spray going), G casts it around
you, T clears it. 54 pairs have their own spell, any other mix works too.
Fire can't be mixed with ice, nor life with poison: the second one is refused and what is picked stays. Wet foes freeze and take more
from lightning, frozen foes shatter, poison catches fire.
The Spells tab lists it all and changes which elements are on the keys.
Test mode on the title screen keeps ultimates, E spells and focus ready, always
allows five elements and lets the map travel anywhere. It uses its own save.
The hero wears a short jacket and trousers.

Fighting, aiming and Blender update
- Crosshair: spells go where it points. It turns red on a foe, and a ring on the ground shows where an area spell will land. Settings can turn it off.
- All 17 elements can be your main magic, each with its own right click, E and Q.
- Staff: four hits in a row, a lunge while running, and a plunge from the air. Click early and the next hit is remembered.
- Spells tab: drag keys to swap them, or click one and then the other. Click the same one again to let go.
- blender/mage.blend holds the mage, the staff and every move: idle, walk, jog, run, 76 casts, a held cast and six staff moves. It needs Blender 5.2 or newer (free, blender.org).
  1. Open mage.blend. In the Dope Sheet, switch it to Action Editor and pick a move, such as attack1.
  2. Click the rig, go to Pose Mode, pick a frame, move (G) or turn (R) a control, press I to save that pose on the frame.
  3. The markers named hit0, hit1 are when the blow lands or the spell leaves, and end is where the move stops. Keep the names of the moves.
  4. Save. In the Scripting tab open export_moves.py and press Run. It writes people/moves.json.
     A marker named loop means the move repeats (idle, walk, run, hold).
  5. Run the build line above to put the new moves in the game.
- blender/make_file.py makes mage.blend from nothing and REPLACES it. Do not run it if you have changed the file.

Movement and keys update
- Standing, walking, running and casting are now Blender moves. The game only adds the slope of the ground to the feet.
- Fixed: the thighs were turned half round in staff attacks.
- A spell now leaves the staff when the move releases it, not when the key goes down.
- Keys: E spell, Q ultimate, R talk/open/light, V or middle click lock on.
- Five element keys (1 to 5). T takes the last element out of the mix, hold T to empty it, hold a number to take that element out.
- Walking, jogging and sprinting come from recordings of real people: the free motion capture library of Carnegie Mellon University (mocap.cs.cmu.edu, recordings 16_47, 35_18 and 104_37), created with funding from NSF EIA-0196217, in the .bvh version by Bruce Hahne. See blender/mocap/READMEFIRST.txt.
- blender/mocap/strides.py fits them to the mage and saves strides.json. moves_more.py turns that into the moves walk, jog and run in mage.blend, where they can be changed like any other move. They hold 40 frames for one stride, so in Blender they play slower than in the game.
- Jumping, falling, landing and climbing are recordings from the same library (49_04 running leap, 13_41 standing jump, 82_03 and 82_04 jumps from a ledge, 13_34 climbing a ladder). blender/mocap/leaps.py fits them and saves leaps.json; moves_more.py makes the moves leap, leap_b, hop, fall, hop_land, land, land_hard and climb from it.
- In a jump the game mixes the standing hop and the running leap by speed. On a cliff the body moves as recorded, with a longer reach, and each hand and foot holds a real point on the rock until its next turn.
- The roll and the crouch are recordings from the same library: 128_11 (run, dive over, roll, run) for the move roll, 136_09 (walk crouched) for sneak and the wait at the start of 136_10 for crouch. leaps.py and strides.py fit them too.
- The four staff strikes are recordings too: 02_07 (swordplay) for attack1 and attack2, 124_07 (baseball swing) for attack3, 79_01 (chopping wood) for attack4. leaps.py corrects the path of the staff, and moves_more.py puts both hands on it.
- Swimming is a real swimmer from the same library: breaststroke 126_04 at an easy pace, front crawl 126_10 with Shift. Standing still in the water he treads it. The staff hangs across the back. swimPose() in src.html plays it.
- The strike in the air (Space, then the staff) and the kneeling staff slam of gravity are key poses in tools/mage_keys.py. tools/mage_moves.py puts them and the swimming into people/moves.json. The strike works from every jump, and the staff comes down as the feet do.
- The sprint gets a layer on top of the recordings (driveRun): the chest leans in and turns against the legs, and both arms follow the average of nine recorded runners, on every body. The numbers are DRIVE in src.html. Hips and head stay calm.
- In strikes and spells the knees point where the feet point: kneesRight() in src.html. Moves that reach down past a knee open it a little (KNEE.give).
- The game mixes walk, jog and run by speed: a jog is the normal pace, Shift sprints, and the walk shows on steep slopes and when starting and stopping.
- blender/moves_more.py holds the walk and run, and blender/casts.py the casts, that make_file.py puts in a new mage.blend.
- Every element has four casts of its own: two that alternate for the basic shot (_b, _c), one for E (_e) and one for the ultimate (_v). Moves starting with x_ are for mixed spells.
- tools/blender/fist.py makes the closed right hand from the closed left one.

Glider update
- The sail opens only with 5 metres of air below you, and needs a second before it can open again.
- Gliding costs 16.5 stamina a second, 1.5 times sprinting (11).
- Opening, flying and folding are Blender moves (glide_open, glide, glide_close). The SAIL control moves the sail.

Falling update
- Falls of 5 metres or more use the falling move, then a crouched landing (Blender moves fall, land, land_hard).
- Fall damage starts at 10 metres: 3.2 health for each metre past that. Water is safe.

New island update
- The land is an eroded height map made in Gaea (free Community Edition: non-commercial use only). The folder gaea holds the project, the guide picture and the exported maps.
- To use another export: put the pictures in gaea/export, run python3 pack.py strong (or medium, light) inside gaea, then the build line above. It writes people/land.json.
- gaea/textures.py makes people/ground.jpg, the rock, turf and gravel surface.
- Saves from the old island start at the last lamp that was lit.

Mix update
- The element picked most leads the mix: its colour, effects, sound and ground marks are stronger and last longer.
- More of the same element makes the spell bigger, such as a larger boulder.

Aiming update
- A spell that lands at a distance shows its outline while F is held and is cast when F is let go: a circle for areas, a small ring on the foe for homing orbs, an arc for plates and traps, a strip for the ground crack. The outline shows at no other time.
- An ultimate that lands at a distance works the same way with Q.
- The crosshair is one dot, closer to the character's head. It turns red on a foe.

Mage update
- The mage's clothes, hair and staff are modelled in Blender. The jacket and trousers are draped by its cloth simulation, and the folds and soft shadows are baked from it. Face, body and skeleton are the ones from before, so all moves still fit.
- The hand closes round the staff, and the wrist follows it in every move.
- Scripts are in tools/blender, in this order: people2.py (body, hands, hair), wear1.py (cloth), wear2.py (other pieces), staff.py, bake.py, shade.py, pack.py. They write people/hero.json; then use the build line above.

Climbing and melee update
- On steep rock the mage lies along the wall, faces it and carries the staff on the back.
- Staff attacks are two-handed: the right hand stays on the lower half of the staff, about 20 cm or more from the left.
- An ultimate roots the mage for a moment with a sign on the ground, then lets go with the music's big hit. Nothing can hurt the mage during the wind-up.
- Staff hits go where the mage faces, or where the movement keys point. Only a locked foe, or one almost straight ahead, turns the mage.

Fire update
- Explosions, flames and smoke are simulated in Blender: tools/blender/sim.py runs the three clips, sheet.py packs them into people/fire.jpg. The feet of the flames on that sheet were rounded off afterwards.
- The sheet holds light, heat and cover, not colour. The game adds colour, size and strength, so every element and mix keeps its own look.

SOUNDS
The sounds in sounds/ were recorded with ElevenLabs. tools/sounds.py cuts, levels and compresses them, and
tools/build.py puts them in the page. Several takes of one sound are named name-1, name-2 and so on.
Any sound without a recording is made up by the game itself, so a missing file never breaks anything.
Everything is recorded: footsteps, swimming, staff swings and hits, a cast, hit and blast for all 17 elements,
breaking wood, falling trees, crumbling rock, gravel, splashes, landing, rolling, the sail, climbing, lamps and
chests, the background (sea, wind, birds, night, lamp fire) and four pieces of music (roaming, night, fight, boss).
Nine more short pieces play during the ultimates. The eight other elements share the closest one.
ElevenLabs' free plan is for non-commercial use and asks for credit: "Sounds made with ElevenLabs".

PHASE 1 UPDATE
Five keys
- Five element keys, 1 to 5. In a new game all five start empty (see FINDING ELEMENTS). Test mode starts with five full keys. Saves from before this keep the elements they had.

Learning and permanent locks
- A new mage knows only the main magic. The others have to be found; the Spells tab gives a hint for each.
- Learning an element locks its opposites for good on that character: fire - ice, shadow - light and life, life - shadow and poison, nature - poison and metal, gravity - time. The game asks first. Water, stone, wind, lightning, sound, arcane and shield lock nothing.
- So one mage can know 11 or 12 of the 17. Eclipse (light and shadow) and Venom thorns (poison and nature) only work in Test mode for now.
- Fire with ice and life with poison still can't be in the same mix. Test mode has no locks.
- An old save keeps its main magic and the keys it had. If two of those were opposites, the main magic wins, then the first key.

FINDING ELEMENTS
- Each of the 17 elements lies in one place on the island (FINDS in src.html): books, rune stones and scrolls. What is found goes on the first empty key.
- Scroll: read it. Most lie in chests; Arcane is at the Ninth Lamp once it is lit.
- Book: answer its riddle. A wrong answer shuts it for 20 seconds.
- Rune stone: wake it, then run to the four small stones around it within 20 seconds (TRIAL in src.html).
- If learning would lock other elements, the game asks first. Saying no leaves the find where it is. An element that is locked can't be taken.
- Finding the magic you already have makes it stronger (60 experience for that element).
- Coming within 26 m of a find puts it on the map as a coloured diamond. Maro tells you where the first one is.

Element levels
- Every element has its own level, 1 to 10. A kill's experience is shared by how much of the damage each element did. Staff hits and companions' damage count towards the total but belong to no element.
- Life, shield and time, when they are not the main magic, count as one equal part of a mix. They also learn from healing, blocking and slowing while a foe is after you.
- Life, shield and time do no damage unless they are the main magic. Alone they only heal, block, slow or push. In a mix the damage counts as if they were not in it, and what they add still works.
- Each level makes that element's magic 3% stronger. The numbers are LOCKS, EMAX, eNeed and ePow in src.html.

Riding the wind
- Only for mages whose main magic is wind, with E.
- No keys, or W: a dash ahead, the way the camera looks. S back, A left, D right, two keys slanting. Space: straight up, about 9.5 metres, high enough to open the sail. Space and a move key: a long leap.
- The keys need not be pressed together: jump, then press E at any moment of the jump.

SIGILS, PLATES AND KITS UPDATE
Mixes
- Arcane turns a mix into a homing orb. It leaves a sigil on what it hits, and the sigil strikes again after 1.5 seconds, or at once when another spell hits that foe.
- Shield no longer makes walls, barriers or domes. F: a plate floats in front of you and blocks that side. G: six plates circle you, soak up hits, and take off 20% of every blow, or 50% if the foe attacks with the element in the mix.
- Life, F: a pulse that heals. G: a healing aura. Mixed with other magic it is a homing orb that sends health back to you.
- Time alone, F: slows one foe, or puts a broken ruin back together for 20 seconds. Time fields also slow foes' shots.
- Arcane + shield, Resonance ward: catches foes' shots and turns each into focus and shield.
- Life + arcane, Mending echo: heals twice. These two can now be mixed.
- Metal + gravity, Magnetic traps: discs that pull foes in, snap shut and crack their armour.

Main magic: right click, E and Q
- Arcane: Resonance bolt, Sigil cascade, Arcane convergence (a beam of arcane from the sky that burns for about two seconds).
- Shield: Aegis bash, Thorns flare (stronger the more your plates soaked up), Bastion slam.
- Life: Vitality siphon, Wither bloom, Cycle of renewal. All hurt gloam moths and the Snuffer 50% more.
- Time: Chrono lance, Stasis fracture (press E again to end it early), Hourglass collapse.
- Bastion slam and Cycle of renewal: tap Q for around you, hold it to aim.

Also fixed: about one foe in five was invisible and could not be knocked back.

STREAMS AND STAFF UPDATE
- Fire with F is a flame from the staff, water a stream that bends, follows the aim and splashes. Hold F to keep them going, up to 6 seconds. The first 0.7 seconds are in the price of the spell, then it takes 7 focus a second, and 2 more for every further element.
- The elements of a mix no longer float round the mage. They lock onto the staff as glowing bands, and its head takes the colour of the mix.
- Keep a flame on the same grass or tree for 3.5 seconds and it catches fire. It burns for 3 seconds and does not spread. Grass is left bare, trees fall. Water and ice put it out. Hot air over burning grass lifts you: jump in and hold Space.
- Gravity: press E again in the air after Uplift to slam down. It hits everything around the landing, harder from higher up, and takes half off the damage of the fall.
- Metal's ultimate is one great anvil from the sky (was: Rain of blades).
- The staff slam from the air no longer saves the mage from the damage of a fall.
- Sprinting slides less: a sharp turn drifts about 0.7 metres instead of 1.7. The grip is the number 28 (and 34 for braking) in heroStep in src.html; lower slides more.
- Sound alone with F is a sonic boom from the hand: one blast that throws and stuns everything ahead (was: a held mist).

STEADIER SPRINT AND FASTER STAFF UPDATE
- The sprint no longer waddles: the hips tilt about 8 degrees instead of 23. The shoulders turn and the body bounces as much as in the jog. The numbers are CALM in blender/mocap/strides.py.
- Staff attacks play 15% faster. The speed is MRATE in src.html.
- The whoosh of the staff now comes with the swing, not with the click. The frame it starts on is w for each attack in FIGHT in src.html.

WEAPON MODELS
- The folder weapons holds low-poly models as separate .glb files: sword, bow, arrow, axe, mage_staff and starter_staff (a plain branch with a rough stone). The origin is where the hand holds each one. The mage carries starter_staff, Dorn the axe, and Isk the bow and the arrow. The sword and mage_staff are not used in the game yet.
- tools/blender/weapons.py makes them: blender -b -P tools/blender/weapons.py (add -- --preview picture.png for a picture).

SLOWER FOCUS UPDATE
- Focus comes back by itself at 1.5 a second (it was 3.2). Staff hits, perfect dodges, tonics, lamps and new levels give the same as before.

STARTER STAFF UPDATE
- The mage now carries weapons/starter_staff.glb. tools/build.py puts it into the page; the name is STAFF there. The old staff is still in people/hero.json (staffM), but it is no longer put into the page.
- STAFF SIZES. A staff for the mage must have: its foot 1.02 m below the grip and its top 1.15 to 1.32 m above it; a straight shaft no more than 2.7 cm from the middle line between 66 cm below and 6 cm above the grip, where the hands hold it; no more than 4.1 cm between 38 and 96 cm above the grip, where the bands of the elements sit; nothing more than 13 cm to the side; and one glowing part, where the spells leave. build.py measures this and stops with the reason if a staff does not fit. mage_staff fits too.
- Standing and walking, the hand holds the staff 6 cm higher (SLIDE in src.html, REST in blender/moves_more.py). The elbow bends now, and the wrist hardly does: 15 degrees or less instead of 51. In every other one-handed hold the staff may lie a little aslant in the palm.

DORN THE DWARF
- people/dorn.json is a dwarf warrior with a red braided beard, and weapons/axe.glb is his axe. He lives on a level shelf beside the way north from the quay, with a chopping block, a log stack and a straw post.
- His own moves are people/dorn_moves.json, made by tools/dorn_moves.py from the key poses in tools/dorn_keys.py. dornMove() in src.html plays them.
- He fights with both hands on the axe. The three strikes are a recording of a man chopping wood (80_71 from the same Carnegie Mellon library, in blender/mocap): from over the left shoulder, from over the right shoulder, and straight down. His left hand slides on the handle, as it does in life. dorn_moves.py keeps hands, handle and arms out of his coat and head.
- He is made from MakeHuman's CC0 body with tools/blender/dorn1.py to dorn4.py, run in that order in one work folder. dorn_hands.py puts new closed fists from dorn1.py into a finished dorn.json, and dorn5.py makes the last repairs (straps under the collar, sleeves inside the wrist guards, no open places under the coat). axe_grip.py makes the handle from weapons.py slim enough for his fists. tools/build.py puts him and the axe into the page.

LIVING WORLD UPDATE
- Bramwen and Isk no longer stand still while they wait for you. Bramwen stays near her new straw hives and tends them. Isk walks widely along the cliff, looks out and draws maps. They turn to you when you come near and stop to talk.
- The map shows every warrior who waits at home, Dorn too, with a green dot, where they are now.
- Where each lives, how far and how fast they walk and what they do there is HOME in src.html. The movement is roam() and roamPose().

WARRIOR RULES UPDATE
- Bramwen, Isk and Dorn are real warriors, with health and levels. One follows you at a time; talk to the one who waits to swap. An old save with both keeps the one who joined last at your side.
- Foes can see, chase, hit and shoot the warrior, and choose between the two of you. The warrior fights by themselves, always at full strength, and steps out of marked boss attacks. You still do most of the damage.
- Healing magic, shields and lamps help them too; your own spells never hurt them.
- All numbers are in WAR in src.html. Without a warrior every fight is exactly as before.

FALLING AND REVIVING UPDATE
- At 0 health your warrior goes down for 60 seconds, shown in a ring above the body. An arrow at the edge of the screen and a sound tell you where they are when you cannot see them. The seconds stop in menus and talks, and they are kept in the save.
- Hold R beside the body to revive. A hit interrupts it. Your main magic decides the kind:
  Restore (life, water, nature, light): 5 seconds, back with 50% health instead of 30%.
  Shock (lightning, fire, sound, arcane): 3 seconds, and enemies near are thrown back.
  Protect (shield, stone, metal, ice): 5 seconds, back with a barrier of 40% of their health.
  Control (time, gravity, wind, shadow, poison): 5 seconds, enemies near are slowed meanwhile.
- When the time runs out the warrior is dead for good, and that is saved at once. A grave stays there; R reads it. The next warrior who follows you will speak of them. The story and the ending work without them.
- A new game brings everyone back. In Test mode a dead warrior comes back after 10 seconds or at the next rest.
- It stays fair: only an enemy's hit can bring a warrior down, never a fall, water, your own magic or being stuck. One hit from above half health leaves 1. A body always lies on ground you can reach. If you are more than 30 metres away the warrior cannot be hurt and comes back to you.
- Travelling by the map while your warrior is down means leaving them to die; the game asks first. Resting at a lamp helps only if the body lies within 12 metres of it.
- If you die while your warrior is down, both wake at the lamp, the warrior with 15% health. To let the 60 seconds go on instead, set mageDeath to 'timer' in WAR.rules in src.html.
- Below 30% health the warrior calls out once in a fight and keeps fighting. What each one does is whenHurt in WAR, and WHENHURT.
- All numbers are in WAR.fall and WAR.rules, all lines in WARSAY. WARMOVE is the one place for a warrior's own moves for lying, getting up and dying; without one they use a simple lying pose.

ORDERS UPDATE
- Your warrior takes five orders: 1 Charge (the foe you lock on or aim at), 2 Taunt (foes near the warrior turn on them, every 12 seconds), 3 Hold (defends the spot you aim at, up to 18 m away; a flag shows it), 4 Guard me (stays close and pushes back foes that come at you), 5 Fall back (leaves the fight and stays behind you). An order lasts until the next one or the end of the fight.
- Three ways, all at the same time: hold Alt and point with the mouse, then let go; Alt + 1 to 5; F1 to F5. B does the same as Alt. Right click, middle click or letting go in the middle cancels. Spells, the mix and the staff do not react while Alt or B is held.
- Time runs at a quarter of its speed while the wheel is open (slowWheel in WAR.rules; 1 turns it off, for co-op). Quick orders do not slow time.
- The mage calls every order aloud, in the voice chosen on the creation screen (ElevenLabs): Lily, Sarah or Laura for a woman, George, Harry or Callum for a man. There is one recording for each voice, warrior and order: voices/lily/call_dorn_charge.ogg and so on. tools/build.py puts every folder in voices into the page; VOX in src.html says who can choose which. A missing sound changes nothing.
- The uncut recordings are the .mp3 files in voices; they are not in the game. Laura, the third woman's voice, is cut and joined from one short sample (voices/laura_sample.mp3): Taunt was recorded later (voices/laura_taunt.mp3).
- The frame above your own bars shows the warrior's name, level, health and order.
- Orders change where a warrior stands and whom they attack, never how hard they hit. Their numbers are in WAR (hold, guard, retreat); the behaviour is warWill() in src.html, the keys, the wheel and the frame are the block "orders: keys, wheel, calls and the party frame".

WARRIORS' SHOTS
- Isk carries a bow: in the left hand while following you, on the back at home. Isk takes an arrow, draws and lets go at the moment the shot leaves. Bramwen sends her bees with a sweep of the arm. This is only a look; the shots and their numbers are the same. It is WARSHOT in src.html, and tools/build.py puts the bow and the arrow into the page.
- A save with broken or missing parts about the warriors is repaired when it is loaded (warMend in src.html).

MEETING THE WARRIORS
- Every warrior follows the same rules, in this order (warRule in src.html). Their quest is done: they join, whatever your level. You are more than 2 levels below them: they refuse for now and say which level they want. They have a quest: finish it. You are 5 or more levels above them: they join at once. Otherwise: a friendly duel.
- Dorn is level 4 and has no quest. Bramwen and Isk have their quests, as before.
- The duel starts only when you agree: R or Enter says yes, N or Escape says no, and there are buttons. Space never says yes. It ends when one of you is down to 15% health. Nobody can die, no potions are used, other foes keep away, and both are healed afterwards. Win and he joins; lose and rest at a lamp before the next try. Walk out of the ring and it ends as a draw.
- All spells work on him in the duel, and only there. If you close the page in a duel, the save has your health from before it.
- There are no orders and no warrior's frame during the duel. The one who follows you watches from the edge of the ring.
- To swap, talk to the one who waits. The other one goes home. This does not work while foes are after you or while the other one is down.
- Warriors say short lines after fights, in a bubble above them. Never two within 20 seconds, and no line again within 10 minutes. Lines are in TALK, next to the ones for falling in WARSAY; homes in HOME, numbers in WAR (WAR.duel for the duel, WAR.rules for the levels).

CHARACTER CREATION
- A new game opens the creation screen: human, elf, half-elf, dwarf or gnome, each as a woman or a man, with height, build and a name. A face, hair and beard can be chosen too: six ready faces for each race (the men have their own), twelve face sliders, eye colours, eleven hairstyles, twelve hair colours and seven beards. Beards are for men, and for dwarf women who want one. The Details page has eight skin tones, age, freckles, six scars, six magic markings and eleven colours of clothes.
- Every race gives something small, shown before you choose: human 5% more experience; elf 7% faster focus; dwarf 10% more health and a smaller push from hits; gnome 5% cheaper mixes of different elements and 5% lighter gliding; half-elf 7% faster stamina and 5% lighter gliding. The numbers are RACE in src.html.
- Size is only looks. Speed, jumps, reach and hits are the same for all. Sizes are PHYS in src.html: how tall, how big the head, how wide.
- An old save is asked once whether it wants a new look. Yes keeps all progress; no keeps the mage as she was, a human.
- Voice: press one to hear it. The choice is saved with the look (look.v). A mage made before this gets Lily or George.
- Men move in their own way (MV names ending in _m, chosen by mv() in src.html): standing, walking, jogging, sprinting, sneaking and the running leap. Every man of every race uses them. The rest (standing jump, landing, roll, climb, crouch, staff strikes) is shared; those are recordings of real people too.
- The men's moves come from the same Carnegie Mellon library: walk 104_19, jog 104_04 and sprint 104_48, all by subject 104, whose walk is listed there as "neutral Male walk"; sneak 77_30, running leap 127_21. The way he stands is posed by hand after how subject 104 stands in 104_55: feet a hip apart and side by side, weight on both legs, hips square, chest up. Speeds are the same as the woman's; his strides are a little longer and slower.
- people/faces.json holds the face sliders, the hairstyles and the beards. tools/blender/faces.py makes it from the mage's own head and MakeHuman's CC0 shapes; the game moves everything along to the head that was chosen. The lists of ready faces, styles and colours are at FACES, MFACE, HAIR, BEARD, HAIRC and EYEC in src.html.
- The men's heads are not the mage's head: OWN in tools/blender/bodies.py gives each race of men its own mix, age, brow, nose and jaw. A look saved before faces could be chosen gets the first face and the hair its race had then (oldHair in src.html); the human woman keeps her braid.
- Another race or body changes nothing else on the creation screen: face, eyes, hair, colours and beard stay until the player changes them.
- The men's trunk is MANLY in tools/blender/bodies.py: flat chest, straight waist, narrow hips. PHYS in src.html holds the shoulders, the arms and, for dwarves, how long the legs are.
- The mage is always an adult. The age slider goes from young adult to old: it changes the shape of the face and draws wrinkles. Hair does not turn grey by itself; pick a grey or white hair colour.
- A magic marking has its own colour, or glows in the colour of your magic. Clothes have their own colour, or go with your magic.
- people/marks.json holds the drawings of wrinkles, freckles, scars and markings. tools/blender/marks.py draws them; headMap() in src.html paints them on the face with the skin tone. Colours and names are at SKINC, TUNIC, SCARS, TATS and TATC.
- The mirror stands outside the house by the first lamp (R). It changes voice, face, hair and details at any time, not race, woman or man, height or build. MIR and mirror() in src.html.
- People say one line about your race the first time you talk, and Maro, Pell and Dorn have one for an old human. RACESAY and OLDSAY in src.html. Nothing else depends on it.
- The first magic of a new game is fire, water, stone or wind (STARTERS in src.html). After that the main magic can be changed once at each of the levels 10, 16, 24, 32, 40 and 48 (SWAPS in src.html), to any element the mage has learned. Unused changes are kept, and the old main magic stays known. Test mode shows all seventeen from the start.
- people/bodies.json holds only the differences between the mage's own body and the other nine, for skin and clothes. tools/blender/bodies.py makes it from MakeHuman's CC0 shapes; all share her joints, so every move fits all of them. It also ties her collar to her shoulders in people/hero.json: run it again after pack.py.
- Hands, arms and staff keep out of the body in every move: clearBody() in src.html feels the chest, hips, legs and head of the body you chose, moves hands and staff clear, and turns the elbow outwards.
