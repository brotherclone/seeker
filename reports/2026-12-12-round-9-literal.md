# Debate report: 2026-12-12 run of 2026-12-12-round-9-literal

## Survivors

### 1. #4: A one-dawn hedgerow cinema that pulls spliced film of the parish's lost breeding birds through its gate on a Mellotron capstan only while surviving birds sing in each lost bird's pitch band, springing it back, bird un-singing, between songs, because no single song can finish a shot, so a lost bird crosses only when neighbours answer each other in time.

- **Ratings:** novelty 1688 · feasibility 1302 · promise 1690
- **Cards:** real-time only, Mellotron, ornithology
- **Lineage:** card swap (domain) of #7 ↑
- **Original:** A one-dawn, unrecorded hedgerow cinema whose 11-second film strips of the parish's lost breeding birds run only while surviving birds sing in the lost bird's pitch band, and spring back between songs, because one song can never finish a strip, so the lost birds surface only where the remaining chorus is dense enough to answer itself before the shot sinks.
- **Machine:** An electromechanical film transport built in the Mellotron's manner. A Steenbeck continuous-motion prism gate with an LED lamp projects onto the sheet. Three spliced 16mm strips sit side by side on a stepper-driven sled that shifts one strip into the gate, as the M400's head shifts tracks. A 24 fps capstan motor and a solenoid pinch roller pull the strip in the gate. Constant-force spring motors on the supply spools, damped by an eddy brake to about 36 fps, pull a strip back when the roller opens. A ratchet pawl drops behind each splice the strip passes. Microswitches sense the strip at its pawl (home), splice passage and a tail stop. A Raspberry Pi 4 with RTC and GPS (for twilight and sunrise) runs a song detector on an omni microphone in a fur windshield, high-passed at 300 Hz. It splits the signal into three bands (300–1000 Hz, 1–3 kHz, 3–8 kHz) and detects syllable onsets above each band's own noise floor. The Pi switches the solenoid, sled, capstan and lamp. All on battery., starting in `dark`

  ```
  dark --civil_twilight--> open / lamp_on
  open --song_low--> running / shift_low, engage_capstan
  open --song_mid--> running / shift_mid, engage_capstan
  open --song_high--> running / shift_high, engage_capstan
  running --band_silence--> sinking / release_capstan
  sinking --band_song--> running / engage_capstan
  sinking --strip_home--> open
  running --splice_passed--> open / release_capstan
  running --roll_end--> ended / release_capstan, lamp_cut
  open --sunrise--> ended / lamp_cut
  running --sunrise--> ended / release_capstan, lamp_cut
  sinking --sunrise--> ended / lamp_cut
  ```

  - States: `dark`: Before civil twilight: the sheet is dark and the birds have not started.; `open`: The sheet is white, every strip is at its pawl and the sled is free. The next song in any band with shots left takes the gate.; `running`: Birds are singing in the gated strip's band, and the capstan is pulling a lost bird forward through the gate.; `sinking`: The band has been silent for 1.5 s. The spring is pulling the strip back and the bird un-sings toward white. Another song in the band can still catch it.; `ended`: Sunrise or the end of all three strips: the lamp is cut, and shots not pulled through are never shown.
  - Inputs: `civil_twilight`: Clock: civil twilight for the site's coordinates on that date.; `song_low`: Detector: a song onset in 300–1000 Hz (wood pigeon, collared dove). Blocked if the low strip is at its tail stop.; `song_mid`: Detector: a song onset in 1–3 kHz (blackbird, song thrush). Blocked if the mid strip is at its tail stop.; `song_high`: Detector: a song onset in 3–8 kHz (wren, robin, dunnock). Blocked if the high strip is at its tail stop.; `band_song`: Detector: a syllable onset, from any bird, in the band of the strip now in the gate.; `band_silence`: Detector: 1.5 s with no syllable onset in the gated strip's band, longer than the gaps inside a song.; `splice_passed`: Microswitch: the gated strip's end splice has passed the pawl, so the shot is through. Fires when some strip still has shots.; `roll_end`: Microswitch: fires instead of splice_passed when the shot just pulled through was the last on all three strips.; `strip_home`: Microswitch: the sinking strip has sprung back against its pawl, so the gate shows clear leader.; `sunrise`: Clock: computed sunrise for the site.
  - Outputs: `lamp_on`: Turns the gate lamp on, showing white on the sheet.; `shift_low`: Steps the sled so the low-band strip is in the gate.; `shift_mid`: Steps the sled so the mid-band strip is in the gate.; `shift_high`: Steps the sled so the high-band strip is in the gate.; `engage_capstan`: Closes the pinch roller on the running capstan, pulling the gated strip forward at 24 fps so the lost bird comes up out of white.; `release_capstan`: Opens the pinch roller. The spring pulls the strip back (the bird runs in reverse toward white) or holds it at its pawl.; `lamp_cut`: Cuts the gate lamp for good.

**prosecutor** (minor, rationale): Putting lost-species presences into a dawn chorus is established in Forgotten Songs and Machine Auguries, so only the Mellotron-strip countersinging gate is new, and it is a mechanism riding on that existing premise.

> The specific machine (band-split song detector driving a rewinding Mellotron-style strip counter) is not found as such. But the core pairing of lost local species with live dawn-chorus conditions already exists. Forgotten Songs (Sydney) plays recordings of locally lost birds on a time-of-day schedule, and Machine Auguries stages a dawn chorus taken over by absent or artificial birds. The catalog's Winter Crow Roost Counting Guide already ties real-time-only to ornithological census. What remains new is the reactive coupling and the mechanism, so this is a close neighbour and not the idea itself.

*Search: 28 results*

- [[winter-crow-roost-counting-guide]] (Winter Crow Roost Counting Guide): Catalog work that already links real-time-only with ornithological counting of birds at a roost.
- [forgotten songs](https://www.cityofsydney.nsw.gov.au/installations/forgotten-songs): Permanent public installation that gives a place its locally lost bird species, timed to their natural daily habits, but it plays fixed recordings and doesn't respond to the living birds.
- [alexandra daisy ginsberg machine auguries](https://www.bildmuseet.umu.se/en/exhibitions/2024/alexandra-daisy-ginsberg--machine-auguries/): Light and sound installation that stages a dawn chorus and has artificial birds take it over, so it shares the dawn-chorus-as-medium premise.

*Advocate rebuts:* The overlap is in the subject, not in how the piece works. Forgotten Songs plays fixed recordings on a schedule and never listens to living birds. Machine Auguries stages a chorus of artificial birds. Neither lets the surviving birds decide, live, whether a lost bird gets seen at all, and that is the whole piece. The crow-roost guide pairs real time with counting, but nothing in it acts on the count. Here a census is never taken: the chorus itself has to answer quickly enough to keep a strip from springing back. Lost species in a dawn setting is a well-known theme, and I don't claim it as new. The gate is the work, and the critic agrees it hasn't been made.

**skeptic** (serious, card_reading `mellotron`): The idea swaps the Mellotron's physical tape strips for a Raspberry Pi counter, so the named artifact never sits in the build at all.

> The mellotron card names a real instrument: an M400-style machine whose tape head shifts across three parallel tracks and whose strips spring back on key release. The idea's own card reading says "I grow it" and then builds a software model of the strip: a 264-frame integer counter in Python on a Pi 4. That is not the Mellotron's mechanism, and it does not use any Mellotron. The builder's kit lists a Moog Grandmother and modular gear but no Mellotron, Chamberlin, or tape transport. Getting a working M400 with intact tapes means a used-instrument hunt that often runs past the $5,000 ceiling, plus rebuilding a tape drive that has not been maintained in decades. Under the literal reading the card's real object is missing, and the Pi counter is code the builder could write without any of the named artifact.

*Advocate concedes:* Fair. A 264-frame integer on a Pi is a picture of a Mellotron, not a Mellotron. Under a literal reading the instrument's real mechanism has to be physically in the build. That mechanism is a capstan that pulls a finite strip against a return spring only while the key holds a pinch roller closed, plus the M400's head that shifts across three parallel tracks. I won't promise an M400 for $5,000, and a 3/8-inch audio tape can't carry pictures anyway. So the revision builds the Mellotron transport itself, in film. Three spliced 16mm strips sit side by side on a sled that shifts across them like the M400 head. A capstan motor and a solenoid pinch roller pull the chosen strip only while its band is singing. Constant-force spring motors pull it back when the roller releases. The Pi only listens and switches solenoids. The strip, the spring and the catch-on-return are physical, as they are in the instrument.

**taste_critic** (serious, rationale): The piece is a self-explaining ecological allegory: the mechanism exists to prove that fewer singers means fewer ghosts, and a deadpan intertitle with species and last-bred year then states the moral outright.

> The idea's real material is strong: lost birds surfacing out of white and sinking back, kept alive only by the neighbours that answer them. Its stated rationale then turns that into a thesis. The text says that the habitat loss which removed the species also keeps them off the screen. The finished thing is built to demonstrate that sentence. Everything is legible and pre-interpreted, so a visitor has nothing left to find out.

Meeting it means standing in a cold field at dawn and watching a white sheet. A wood pigeon coos and a faint turtle dove swims up and sinks. After a long wait, one shot makes it to a title card reading something like 'Turtle Dove, last bred 1987.' That is the extinction-memorial placard: a ghost, a date and a hushed audience nodding. It is a very familiar register, the nature-writing elegy or museum 'lost species' installation, and it asks for solemn agreement instead of unsettling anyone.

The hard determinism also drains the uncanny. Detector bands map to taxa by pitch, a counter runs forward or back, and a title appears at frame 264. The dead birds never behave strangely. They are progress bars that are tied to a conservation statistic. A dreamlike version would let the wrong ghost appear, or would let the footage itself be odd. Here the content of the 11-second shots is the least-specified part, while the trigger logic is specified to the millisecond.

The heartbreak is there, but it is explained to you. The last-year title card is the most didactic gesture, and the sunrise cutoff exists mainly to illustrate scarcity.

*Advocate concedes:* Right about the intertitle and the thesis sentence. A name-and-date card turns the piece into a memorial placard. My rationale explained the moral when the machine should simply show it. Both go. Nothing is labelled now. A finished shot runs through its splice into the next lost bird on the same strip, so a dense band can carry one ghost straight into another. The determinism stays, because the birds are the only performers and they have to be able to drive it. But the strangeness now comes from the film itself. Each 11-second shot is archival footage of one bird singing or moving. When the hedge falls quiet, the spring pulls the strip back through a continuous-motion prism gate, and the lost bird visibly un-sings and un-flies, backwards, into the clear leader. A wren calls up a corn bunting. A wood pigeon drags a turtle dove forward and then lets it fall back. Nobody tells you which bird you saw or when it was last here.

### 2. #3: A one-take nave requiem of projected fold-in cards that folds each war-diary entry only while the congregation sings, sags back open when it breathes, and scores a lasting crease at every breath, because each dead Pal's name arrives marked by the singing it took, and the closing hour cuts whoever the room didn't reach.

- **Ratings:** novelty 1412 · feasibility 1601 · promise 1625
- **Cards:** real-time only, the Mad Fold-In, liturgy
- **Lineage:** card swap (historical-artifact) of #7 ↑
- **Original:** A one-take nave requiem of projected fold-in cards, where the congregation's sung 'let perpetual light shine upon them' folds each war-diary entry until its outer bands join into a dead Pal's name, because the printed A and B marks show the room exactly where to stop singing, and every miss leaves a permanent crease.
- **Machine:** A Raspberry Pi with a real-time clock module. It runs this state machine and a software 3D page-fold renderer. While the voice gate is open, the renderer advances the fold at a rate proportional to sung band energy above the silence floor. While the gate is closed, it relaxes the fold back toward open at a slow fixed rate, and it keeps a 2 s history of fold positions so that creases can be back-dated. A reverb-slope voice detector runs on a chancel cardioid microphone aimed at the pews, with the RT60 measured beforehand by a balloon pop in the empty nave. The Pi drives a video projector and a bell sample through the church speakers., starting in `dark`

  ```
  dark --zero_hour--> open / lamp_on, load_next_card
  open --voice_held--> folding / fold_in
  folding --voice_dropped--> slackening / score_crease, relax
  folding --marks_meet--> folded / stop_fold, toll
  slackening --voice_held--> folding / fold_in
  slackening --fully_open--> open
  folded --dwell_done--> open / load_next_card
  folded --roll_end--> ended / lamp_cut
  open --closing_hour--> ended / lamp_cut
  folding --closing_hour--> ended / lamp_cut
  slackening --closing_hour--> ended / lamp_cut
  folded --closing_hour--> ended / lamp_cut
  ```

  - States: `dark`: Before zero hour: screen dark, church quiet.; `open`: A man's card lies flat open, possibly already creased. The diary line sits between the A and B marks, and the card waits for the room's voice.; `folding`: The room is singing. The middle band creases inward and A moves toward B, faster as the sound fills out.; `slackening`: The room has breathed or fallen silent mid-fold. A crease has been scored where the voice stopped, and the page is sagging slowly back toward open.; `folded`: A has met B and the page is locked shut. The name reads, crossed by every breath-crease. The bell's tail is dying and the detector is deaf.; `ended`: The lamp is cut. Unreached names are never shown.
  - Inputs: `zero_hour`: The real-time clock reaches the war diary's recorded zero hour on the anniversary.; `voice_held`: The microphone detector: energy in the 150 to 800 Hz band rises above the room's silence floor, or against the measured reverb decay, for 0.3 s. The congregation is singing.; `voice_dropped`: The microphone detector: band energy falls at or faster than the nave's measured reverb slope for 0.6 s. The congregation has stopped or breathed, and a reverb tail alone does not count as singing.; `marks_meet`: The fold renderer's position reaches the point where A meets B. The distance is set by the width of that man's diary line.; `fully_open`: The fold renderer's position has relaxed all the way back to flat.; `dwell_done`: A timer of the measured RT60 plus 2 s after the toll. It fires only if more names remain on the roll.; `roll_end`: Fires instead of dwell_done when the folded name was the last on the roll.; `closing_hour`: The real-time clock reaches the war diary's recorded closing hour.
  - Outputs: `lamp_on`: Turns the projector lamp on.; `load_next_card`: Shows the next man's card flat open, in roll order, and re-arms the voice detector.; `fold_in`: Starts advancing the 3D page fold from its current position, at a rate following the live sung band energy.; `score_crease`: Draws a permanent crease line across this man's card at the fold position recorded 0.6 s before voice_dropped, where the voice actually stopped. It stays on the card for the rest of the night.; `relax`: Starts the page sagging slowly back toward open from its current fold position, with its creases kept.; `stop_fold`: Locks the fold shut at A meeting B.; `toll`: Strikes one bell through the church speakers and mutes the voice detector until dwell_done or roll_end.; `lamp_cut`: Cuts the projector lamp for good.

**prosecutor** (minor, machine): Voice-driven paper folding (Fold Loud) and software Fold-Ins already exist, and the catalog already pairs live-only performance with liturgical response; only the stop-window scoring and the permanent crease are new.

> The fold-in mechanic itself (A meets B, hide the middle, join outer bands) is Jaffee's, and a software version exists as a CSS web effect. Voice-driven paper folding already exists in Fold Loud (SIGGRAPH) and Google's voice-controlled paper sculptures. The catalog holds real-time liturgical works in which a live congregation or choir answers projected or sung text (Antiphon, the Easter Vigil projection post, Voices of Light). What remains new is the combination: a congregational-response stop window, a permanent crease and the war-diary memorial. That is a recombination of known parts, so it is a close neighbour, not a duplicate. I found no existing piece with a voice-gated fold that has a tolerance window and keeps a crease.

*Search: 36 results*

- [[antiphon]] (Antiphon): Catalog work linking live-only performance with liturgical call and response.
- [[singamen-giamusic-com-easter-vigil-projection-post]] (singamen.giamusic.com Easter Vigil projection post): Catalog work on projected liturgy cued live for a congregation.
- [[voices-of-light]] (Voices of Light): Catalog work pairing liturgical text with live-only performance.
- [The Mad Magazine Fold-In Effect in CSS](https://metafilter.com/187474/The-Mad-Magazine-Fold-In-Effect-in-CSS): A software fold-in that runs the A-to-B fold on screen; it has no voice input, window or crease.
- [Joo Youn Paek: Fold Loud](https://digitalartarchive.siggraph.org/?p=17540): Interactive art in which voice drives paper folding; this is the nearest precedent for the voice-to-fold machine.
- [Mad Fold-in](https://en.wikipedia.org/wiki/Mad_Fold-in): Describes the print mechanism of the Fold-In that the idea adopts.

*Advocate rebuts:* The prosecutor finds the parts and then finds no duplicate. Fold Loud turns breath into origami as a toy interaction. The CSS fold-in is a hover effect. Antiphon and Voices of Light have no image that the response physically changes. None of them has a fold the room's voice holds shut, that sags open when the room breathes, that keeps a scar at every breath, and that a wall clock cuts off at the war diary's closing hour. That is the piece, and it is what the revision keeps. Every new work is made of known parts. The prosecutor's own conclusion is 'close neighbour, not a duplicate', so this does not count against the idea.

**skeptic** (serious, machine): The voice gate's 0.6 s drop confirmation plus the 0.6 s render lag leaves about 1.2 s of fold travel after the room stops, past the 0.8 s window.

> The state machine says a room that lands on the mark is clean, but it never accounts for latency. voice_dropped only fires after 0.6 s of falling band energy, and the gate stays open until then, so fold_in keeps advancing while the choir is already silent. The renderer also runs 0.6 s behind the audio, so stop_fold reaches the page about 1.2 s after the last note. The aligned window is 0.8 s wide, so a perfectly paced congregation that stops exactly on the marks still trips window_passed and gets a crease. The machine scores the detector's latency as the room's error. Until the Pi compensates for that lag, the piece punishes the choir for the Pi's own delay and creases cards that were correctly timed. This is fixable with a predictive stop or a shorter drop window, so it is serious rather than fatal, but as specified the machine does not do what the idea claims.

*Advocate concedes:* Correct, and as specified the stop window was broken. The 0.6 s drop confirmation plus the 0.6 s render lag gives about 1.2 s of travel after the last note, which overruns a 0.8 s window. A perfectly timed room would have been creased for the Pi's latency. The revision removes the judged stop window entirely, so latency can no longer turn into a verdict. The fold now follows the live voice gate with no render delay. An overfold is impossible because the page locks when A meets B, as paper does. Each crease is back-dated through the renderer's fold history to where the voice actually stopped, so the scar sits where the room breathed, not where the detector noticed.

**taste_critic** (serious, behavior): It turns a requiem into a pass/fail rhythm game, with grief reduced to hitting a 0.8 s timing window, so the room watches arrows instead of mourning and the fold-in's uncanny reveal becomes a reward for competence.

> Meeting this in the nave would feel like a rhythm game in a church. A bar fills, you hold a note, you try to release inside a 0.8 s window, and you get pass or fail. After three cards the room knows the loop: open card, sing, watch the arrows, stop, bell or crease. Every man gets the same 5 to 10 second beat. The grief becomes a performance metric, which is the cliché of gamified solemnity, like a memorial run as a skill-check. The names are a reward for getting the timing right, so a man who is lost to the crease is lost to the room's sloppiness. That is more insulting than haunting. The worst moment is the room singing 'let perpetual light shine' while it watches for the arrow. People will stop mourning and start counting. The fold-in is a strange and funny trick, where a record is folded away and a hidden face or name appears. Here that is flattened into target practice. A dreamlike version would let the fold drift, lag or answer the voice unpredictably, so the room feels the page listening. This version makes the page a strict judge. The lamp cut that leaves men unshown and the permanent creases are good, but they only serve the scoreboard. The uncanny has been engineered out in favour of legibility, and the rationale says so itself.

*Advocate concedes:* This is the better idea hiding inside the first one. A 0.8 s release window made a requiem into a rhythm game: the room would count instead of mourn, and a man lost to a crease would be lost to the room's sloppiness. In the revision there is no pass or fail. The page listens. It folds only while the room sings, its speed follows how full the sound is, and it slackens back open whenever the room breathes. Each man's fold needs more than one response, so every name arrives scored by the breaths it took. Then the crease is a record of mourning, not a penalty. The stakes stay, but they are honest and outside any single person: the war diary's closing hour cuts the lamp, and a hesitant or thin room simply reaches fewer men. The room watches the page give way when it falls silent, which is the uncanny part, and the strange trade of the fold-in survives: the official record is folded away and the man appears.

### 3. #5: A Rogationtide church-tower lens room that, at each Litany petition's end, rolls a Kriegsspiel spotting die to keep its mirror tracking the walking procession or lose contact and park on the empty road ahead, because the umpire's sticky contact and dead ground let stay-behinds keep the Litany with the bounds in live lens-light nothing can record.

- **Ratings:** novelty 1630 · feasibility 1325 · promise 1624
- **Cards:** real-time only, Kriegsspiel, liturgy
- **Lineage:** reworking of #13 ↑
- **Original:** A Rogationtide tower camera obscura that, at each sung petition's end, rolls a spotting die to aim its mirror at the walking procession or at the empty road ahead, because a Kriegsspiel umpire's turn-by-turn sighting lets the stay-behinds keep the Litany with the bounds in live lens-light that nothing can record.
- **Machine:** An ESP32 in the tower with a hardware noise source. It drives steppers that turn the tower's head mirror to any computed bearing and elevation, and a servo shutter over the lens. Over LoRa it receives from an ESP32 unit on the processional cross. That unit carries GPS, dead-ground geofences drawn from the tower's line-of-sight map, a lychgate geofence, and the cantor's wired thumb button. The tower holds the boundary route, so it can compute the cross's bearing, the route point 300 m ahead, and the point where each dead stretch comes back into view. It rolls the die against a threshold that depends on the state: 5-6 to win contact, 2-6 to hold it., starting in `seeking`

  ```
  seeking --petition_contact--> in_contact / shutter_blink, track_cross
  seeking --petition_no_contact--> seeking / shutter_blink
  in_contact --petition_contact--> in_contact / shutter_blink
  in_contact --petition_no_contact--> seeking / shutter_blink, park_ahead
  seeking --enter_dead_ground--> dead_ground / park_reappear
  in_contact --enter_dead_ground--> dead_ground / park_reappear
  dead_ground --petition_contact--> dead_ground / shutter_blink
  dead_ground --petition_no_contact--> dead_ground / shutter_blink
  dead_ground --leave_dead_ground--> in_contact / track_cross
  seeking --enter_gate--> ended / shutter_close
  in_contact --enter_gate--> ended / shutter_close
  dead_ground --enter_gate--> ended / shutter_close
  ```

  - States: `seeking`: No contact: the table shows a still, live, empty stretch of road ahead of the procession, waiting; `in_contact`: Contact held: the table pans with the procession, showing the cross and small figures walking the bounds live; `dead_ground`: The procession is in a stretch the tower cannot see; the table shows the empty spot where it will come back into view; `ended`: The procession is back at the lychgate, the shutter is closed for good, and the watchers wait for the door
  - Inputs: `petition_contact`: The cantor presses the button at a petition's close and the tower's noise die makes contact: 5-6 while seeking, 2-6 while holding contact. In dead ground the roll is made but changes nothing; `petition_no_contact`: The cantor presses the button at a petition's close and the tower's noise die fails to win or hold contact; `enter_dead_ground`: The cross unit's GPS enters a stretch of the bounds that the line-of-sight map marks as hidden from the tower; `leave_dead_ground`: The cross unit's GPS leaves a hidden stretch and comes back into the tower's line of sight; `enter_gate`: The cross unit's GPS enters the churchyard lychgate geofence
  - Outputs: `track_cross`: Sets the head mirror to follow the cross continuously, turning to the bearing computed from each GPS fix, so the table pans with the procession; `park_ahead`: Parks the head mirror on the route point 300 m ahead of the cross's last fix and holds it there, a still live frame of empty road; `park_reappear`: Parks the head mirror on the point where the route leaves the current dead stretch; `shutter_blink`: Closes the lens shutter for one second and reopens it, the watchers' cue to sing the response; `shutter_close`: Closes the lens shutter for good, darkening the table

**prosecutor** (minor, machine): A fixed-bearing mirror cannot track a walking procession, so the hit state shows a distant stretch rather than the procession, and the die only withholds a view the GPS already gives.

> The idea's pieces each exist separately. Live-only tower camera obscuras (Edinburgh's mirror-head design) are an old form. Beating the Bounds has been used as a locative-art frame, for example Cluett's 2016 piece. The catalog holds Kriegsspiel and liturgy works that pair with real-time-only: live Kriegsspiel staff-command sessions, and Antiphon and Voices of Light for liturgy. I found no single work that combines all of them. The real-time-only claim is weak. A mirror aimed by a die between four preset bearings is not a live view of a moving procession. The table would show a fixed field of view, with small figures at distance and no tracking. The die-and-umpire layer is also mostly decoration. The cross unit already knows the true position, so the die only randomly withholds a view that the machine could show every time.

*Search: 35 results*

- [[iks-live-kriegsspiel-staff-command-napoleonic-battle-of-sedan]] (IKS Live - Kriegsspiel Staff Command - Napoleonic Battle of Sedan): A live Kriegsspiel session run by an umpire in real time, so the umpire's turn-by-turn sighting mechanism is already established.
- [[antiphon]] (Antiphon): Live liturgical call and response, which is the same response-cue structure.
- [[exterkamp-kriegsspiel-pr-410-courier-delay]] (exterkamp/kriegsspiel PR #410 courier delay): Kriegsspiel with courier delay, a related fog-of-war mechanism that delays or withholds information.
- [Beating the Bounds (Seth Cluett)](https://wavefarm.org/ta/archive/works/mxdq41): A locative sound-art piece that uses the parish boundary-walking tradition as its frame.
- [what is a camera obscura](https://www.camera-obscura.co.uk/article/what-is-a-camera-obscura): Describes the tower mirror-head camera obscura, which is live-only and uses a rotating mirror.

*Advocate concedes:* You're right about tracking. With four preset bearings, the 'hit' picture is a fixed stretch of field that the procession walks through. It is not a view of the procession. The cross unit already sends GPS, so the revision works out the cross's bearing from the tower and turns the mirror continuously to follow it. I don't accept that the die is decoration just because the machine 'could show it every time'. Holding back what the machine knows is exactly what a Kriegsspiel umpire does: he keeps the true map and gives players only the sight they have earned. The revision makes that holding back visible in the room. Contact is hard to win and easy to keep, a low roll can lose it, and dead ground always loses it. I accept the cited works as precedents for the separate parts. None of them puts an optical picture that can't be recorded under an umpire's spotting rule inside a walked liturgy.

**skeptic** (serious, machine): Four fixed mirror bearings cannot hold a walking procession in frame, so the 'live' picture is a brief snapshot at each sector rather than a view of the cross moving.

> The machine cannot do what the idea says. The head mirror has exactly four fixed bearings (aim_north, aim_east, aim_south, aim_gate), and each bearing gives a fixed field of view. The cross unit's GPS only reports which geofenced sector the procession is in, not where it is within that sector, so the stepper has no way to follow the cross while it walks the stretch. The text says the table shows 'the procession live, small figures and the cross moving through the fields', but a stretch of a few hundred metres walked at roughly 1 m/s leaves a fixed frame in well under a few minutes, and at the working distance the figures are only a few pixels tall. That needs a long-focal-length lens, a tower with clear line of sight to every boundary stretch, and a permission from the parish to put a mirror on its tower. The petition-end detector is a second weak point. An end-of-phrase silence detector on an outdoor mic, with wind and a mixed choir, will misfire often enough that the die is rolling on noise. Parts for the ESP32, LoRa, GPS, stepper and servo exist. The optics, the tower access and the tracking do not, and the builder has none of them.

*Advocate concedes:* Fixed bearings plus sector-only GPS can't keep the cross in frame. I also concede that a silence detector on an outdoor mic, with wind and a mixed choir, would make the die roll on noise. The fixes: the cross unit now sends a GPS fix every couple of seconds, and the tower turns the mirror to the computed bearing. Petition ends now come from a thumb button the cantor presses on the closing words of each petition. That is a performer's input, and it is reliable. On line of sight: the tower no longer has to see every stretch. The geofences are drawn from a map of what the tower can see (a viewshed), and hidden stretches become dead ground, a real Kriegsspiel category. On figure size: I concede the figures will be small. But a tower lens-and-mirror head with a long-focus lens covers about 1.5 km, and Edinburgh's shows individual walkers. A processional cross, banners and thirty people in a line read clearly as a moving group. Lens-and-mirror heads can be bought from the makers. The tower needs the parish's permission, and Rogation is the parish's own rite.

**taste_critic** (serious, machine): The Kriegsspiel umpire is a bare coin flip between two fixed mirror angles, and the seen/unseen states behave identically on every output, so the fog-of-war that makes the umpire interesting never appears in the room.

> The Kriegsspiel card is reduced to a 50% coin flip between two mirror angles, so the machine is decoration. The seen/unseen states show it most clearly. `north_seen` and `north_unseen` produce identical outputs on every input, and a hit from either leads to the same aim. The only difference is that a miss from `seen` falls back to `unseen`, which nobody in the room can perceive. The watchers cannot tell 'sight held' from 'sight won again'. Kriegsspiel's real content is fog of war: contact that persists, decays, or has to be re-established, and an umpire who withholds the map. None of that shows up here. The die flips between procession and road, and the bearings are fixed by GPS sector. Meeting the finished thing, you would sit in a dark tower looking at a lovely moving picture of fields. About half the time the picture shows a gate with no one at it, and the shutter blinks at every petition. After a few turns you would read the empty road as bad reception or as the procession not having arrived yet. You wouldn't read it as an umpire's 'road reported clear'. The uncanny image of the land waiting without its people is strong. But the die and the umpire add randomness with no rule the watchers can feel, and what is left is a camera obscura with a metronome. It falls into the familiar cliché of the sacred-technology installation, where a chance element is added to a ritual and called a structure. A version that kept the empty-road image and let the blink and the stay-behinds' response carry it would be stronger.

*Advocate concedes:* This is the critique that matters. The seen and unseen states produced the same outputs, so the fog of war was invisible and the empty road looked like bad reception. In the revision, each state gives a picture the watchers can tell apart. In contact, the image pans as the mirror follows the walking cross. While seeking, the frame sits still on the road about 300 m ahead and stays there through missed rolls, so the empty road waits. Sometimes the procession walks into that waiting frame before contact is won. Contact is sticky: winning it needs a 5 or 6, but keeping it needs only 2 to 6. So the watchers get long runs of sight and long waits, not a coin flip at every petition. In dead ground, the mirror waits on the spot where the route comes back into view, and the procession is sighted walking out there. After a few petitions the room has learned the umpire's rules from the image itself. I keep the blink as the call and the empty-road image, which you named as the strong core, and the die now shapes both.

## The rest, by promise

| # | Idea | Novelty | Feasibility | Promise | Outcome | Lineage |
|---|---|---|---|---|---|---|
| 13 | A live, unrecorded nave intertitle requiem whose names develop from blank only while the congregation's sung 'let perpetual light shine upon them' sounds, each on an 11-second Mellotron-style strip that springs back when the room falls silent, because one 7-second response cannot fix a name, so the dead surface only when the room answers again before the half-name sinks. | 1464 | 1616 | 1604 | revised | carried #7 |
| 8 | A live two-cabin forest film whose umpire is a living oyster-mushroom bridge: a knock pulses one end, both walls cut to the bridge's live picture and crackle, and only a spike reaching the far end cuts that wall to the knocker live, because runners that arrive late, get lost or fire unbidden make the fungus the film's editor. | 1535 | 1381 | 1546 | revised | card swap (domain) of #13 ↑ |
| 15 | A Vespers projection of the parish's 1950s procession film that splits the dead into two stacked copies when decani sings, three when cantoris answers, darkness at each asterisk and one sharp procession only in the full antiphon, because Rhythmicon flash rings caught mid-pull-down show their count as offset frames, collapsed into one by the full choir. | 1565 | 1462 | 1543 | revised | carried #6 |
| 6 | A live-cinema Tenebrae hearse that, at each psalm's end, has an umpire roll a die on a Kriegsspiel odds table chosen by how many face-strips each choir side has left, and shutters the losers, because Kriegsspiel attrition compounds: every lost strip worsens that side's odds, so the rite's fixed clock of darkness becomes a rout whose timing differs nightly. | 1440 | 1572 | 1509 | revised | reworking of #13 ↑ |
| 10 | A three-projector Tenebrae triptych stepping prints of one found 16mm reel of the parish leaving Mass: centre at one frame per beat, each flank at as many frames per beat as candles burn on its side of the hearse, because alternate snuffing walks the flanks down the Rhythmicon's ratios 7:6, 6:5 … 2:1 against that fundamental. | 1534 | 1440 | 1498 | revised | reworking of #6 ↓ |
| 1 | A prie-dieu film for Compline whose load-cell kneeling pad is a Mellotron key, playing an 8-second three-track 16mm strip of a schola singing 'In manus tuas' only while someone kneels, because a strip that sings only under a still, kneeling body and falls silent when they rise makes genuflection the tape transport and stillness the steadiness of the chant. | 1394 | 1664 | 1473 | revised | reworking of #7 ↓ |
| 11 | A Vespers projection of the parish's 1950s procession film, cut into four Nim heaps of shots, that snaps dark the shot each sung phrase ends on plus its passage's tail, while a Nimatron nim-sum reply fades other shots away, because the dead always take the last image by fade, never by snap, until the Gloria restores it. | 1566 | 1464 | 1464 | revised | card swap (historical-artifact) of #6 ↓ |
| 14 | A live two-church Vespers film whose umpire box, on a die roll at each verse's end, swaps the speaking church's picture on the far wall for that far congregation's own live silent image, because a church answering a call it never heard sings the fixed office to its own faces until the unseen, cut side sings out. | 1565 | 1385 | 1449 | revised | carried #13 |
| 12 | A hand-cranked microfilm reader of the town paper's reel that xenon-strobes each day's issue in Rhythmicon rings, adding a ring for every same-length issue cranked through without slowing and collapsing to the masthead downbeat when the paper changes size, because the town's own run of thin and fat editions then writes the polyrhythm's build and fall. | 1547 | 1485 | 1400 | revised | card swap (domain) of #6 ↓ |
| 2 | An Exsultet film whose 8-second Mellotron-style strips lean a flame toward the next taper while the deacon's throat mic hears him sing, lighting the wick only if he breathes in the strip's last two seconds, because a phrase too short springs back and one held past the tape's end goes black, so the row records breaths that landed. | 1494 | 1656 | 1381 | revised | reworking of #7 ↓ |
| 7 | A live, unrecorded Vespers film whose switcher turns to a new live camera page after each response, dragged toward whichever stall sang louder, because a fixed rite lets a congregation steer a branching film without changing a word, and only two responses sung in perfect blend reach the hidden page: the congregation's own faces, seen from the altar. | 1347 | 1567 | 1380 | revised | card swap (historical-artifact) of #13 ↓ |
| 9 | A glass-disk strobe projector for the Easter Vigil's Litany of the Saints that blurs twelve rings of walking servers during each sung invocation, then flashes k times per turn on the people's "ora pro nobis" so only rings divisible by k stand and march in step, because a Rhythmicon disk sampled at harmonic k holds its multiples still. | 1317 | 1580 | 1314 | revised | reworking of #6 ↓ |

## Lineage

**#13 (was #7):** A live, unrecorded nave intertitle requiem whose names develop from blank only while the congregation's sung 'let perpetual light shine upon them' sounds, each on an 11-second Mellotron-style strip that springs back when the room falls silent, because one 7-second response cannot fix a name, so the dead surface only when the room answers again before the half-name sinks.
- promise 1604
- #4 card swap (domain) of #7 ↑, promise 1690
- #3 card swap (historical-artifact) of #7 ↑, promise 1625
- #1 reworking of #7 ↓, promise 1473
- #2 reworking of #7 ↓, promise 1381

**#14 (was #13):** A live two-church Vespers film whose umpire box, on a die roll at each verse's end, swaps the speaking church's picture on the far wall for that far congregation's own live silent image, because a church answering a call it never heard sings the fixed office to its own faces until the unseen, cut side sings out.
- promise 1449
- #5 reworking of #13 ↑, promise 1624
- #8 card swap (domain) of #13 ↑, promise 1546
- #6 reworking of #13 ↑, promise 1509
- #7 card swap (historical-artifact) of #13 ↓, promise 1380

**#15 (was #6):** A Vespers projection of the parish's 1950s procession film that splits the dead into two stacked copies when decani sings, three when cantoris answers, darkness at each asterisk and one sharp procession only in the full antiphon, because Rhythmicon flash rings caught mid-pull-down show their count as offset frames, collapsed into one by the full choir.
- promise 1543
- #10 reworking of #6 ↓, promise 1498
- #11 card swap (historical-artifact) of #6 ↓, promise 1464
- #12 card swap (domain) of #6 ↓, promise 1400
- #9 reworking of #6 ↓, promise 1314

## Judge health

Pairs judged in both orders. How often the idea shown as A won:

- novelty: A won 75 of 120 (62%); 15 of 60 pairs split between the two orders
- feasibility: A won 62 of 120 (52%); 4 of 60 pairs split between the two orders
- promise: A won 67 of 120 (56%); 9 of 60 pairs split between the two orders

Critique severities (this run's debates):

- prosecutor: fatal 0, serious 4, minor 8
- skeptic: fatal 1, serious 11, minor 0
- taste_critic: fatal 0, serious 12, minor 0

Defense outcomes: defended 0, revised 12, withdrawn 0

Prior-art search: 12 of 12 prosecutions with results, 0 with errors, 23 citations

## Provenance

- Generation: `generations/2026-12-12-round-9-literal.yaml` (sha256 `a3bd20dc1550`)
- Git commit: `3047a5566e93432690dd28d86e7fc48aad3c50f4`
- Tournament seed: 7
- Catalog at start: `6e7dd45afc49`
- Started: 2026-12-12T07:36:25.492211+00:00
- Stop reason: finished
- Roles: prosecutor `875fd83a0330`, skeptic `715c98c0fc0a`, taste_critic `35f2b6ae593e`, advocate `93cd4223fcc1`, judge `6912eed7650e`
- Usage: 329,009 in / 361,684 out tokens, 24 searches
- Estimated cost: $10.04 of a $10.75 budget
