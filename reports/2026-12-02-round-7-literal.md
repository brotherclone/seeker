# Debate report: 2026-12-02 run of 2026-12-02-round-7-literal

## Survivors

### 1. #1: A live two-church Vespers film whose umpire box, on a die roll at each verse's end, swaps the speaking church's picture on the far wall for that far congregation's own live silent image, because a church answering a call it never heard sings the fixed office to its own faces until the unseen, cut side sings out.

- **Ratings:** novelty 1635 · feasibility 1365 · promise 1604
- **Cards:** real-time only, Kriegsspiel, liturgy
- **Lineage:** reworking of #13
- **Original:** A live, unrecorded two-church Vespers film whose projected link is ruled by an umpire box that, at each verse's end, rolls a die for only the speaking church's direction, because a silenced congregation can't see its own cut and learns of it only when the other church stops answering, and only by singing out can it win its picture back.
- **Machine:** Two Raspberry Pis joined by a LoRa control radio, one with a hardware noise source running a small Python state machine. Each nave has a microphone with level and silence detectors, a nave camera, a GPIO-driven analog composite video switch and audio gate, and a projector. The two naves are linked across the valley by line-of-sight analog 5.8 GHz FM video-and-audio transmitter/receiver pairs, which carry no frame buffer., starting in `both_open`

  ```
  both_open --a_pass--> both_open / a_to_b_open
  both_open --a_fail--> a_cut / b_wall_mirror
  both_open --b_pass--> both_open / b_to_a_open
  both_open --b_fail--> b_cut / a_wall_mirror
  both_open --a_forte--> both_open / a_to_b_open
  both_open --b_forte--> both_open / b_to_a_open
  a_cut --a_pass--> a_cut / b_wall_mirror
  a_cut --a_fail--> a_cut / b_wall_mirror
  a_cut --b_pass--> a_cut / b_to_a_open
  a_cut --b_fail--> both_cut / a_wall_mirror
  a_cut --a_forte--> both_open / a_to_b_open
  a_cut --b_forte--> a_cut / b_to_a_open
  b_cut --a_pass--> b_cut / a_to_b_open
  b_cut --a_fail--> both_cut / b_wall_mirror
  b_cut --b_pass--> b_cut / a_wall_mirror
  b_cut --b_fail--> b_cut / a_wall_mirror
  b_cut --a_forte--> b_cut / a_to_b_open
  b_cut --b_forte--> both_open / b_to_a_open
  both_cut --a_pass--> both_cut / b_wall_mirror
  both_cut --a_fail--> both_cut / b_wall_mirror
  both_cut --b_pass--> both_cut / a_wall_mirror
  both_cut --b_fail--> both_cut / a_wall_mirror
  both_cut --a_forte--> b_cut / a_to_b_open
  both_cut --b_forte--> a_cut / b_to_a_open
  both_open --office_hour--> ended / a_wall_mirror, b_wall_mirror
  a_cut --office_hour--> ended / a_wall_mirror, b_wall_mirror
  b_cut --office_hour--> ended / a_wall_mirror, b_wall_mirror
  both_cut --office_hour--> ended / a_wall_mirror, b_wall_mirror
  ```

  - States: `both_open`: Both directions carry, and each church sees and hears the other; `a_cut`: A's voice no longer reaches B. B's wall shows B's own silent image, and A sees B fail to answer; `b_cut`: B's voice no longer reaches A. A's wall shows A's own silent image, and B sees A fail to call; `both_cut`: Neither direction carries, and each church sings toward its own mute reflection; `ended`: The office is over and each wall mirrors its own nave for good
  - Inputs: `a_pass`: Church A's nave mic detects the end of its verse and the Pi's hardware noise die rolls 3-6; `a_fail`: Church A's nave mic detects the end of its verse and the die rolls 1-2; `b_pass`: Church B's nave mic detects the end of its verse and the die rolls 3-6; `b_fail`: Church B's nave mic detects the end of its verse and the die rolls 1-2; `a_forte`: Church A's nave mic peak passes the forte threshold, at most once per verse; `b_forte`: Church B's nave mic peak passes the forte threshold, at most once per verse; `office_hour`: The Pi's real-time clock reaches the fixed closing hour of the office
  - Outputs: `a_to_b_open`: Sets B's analog video switch to the incoming radio picture from A and opens B's audio gate on A's radio sound; `b_wall_mirror`: Sets B's analog video switch to B's own nave camera and closes B's incoming audio gate, so B's wall shows B itself in silence; `b_to_a_open`: Sets A's analog video switch to the incoming radio picture from B and opens A's audio gate on B's radio sound; `a_wall_mirror`: Sets A's analog video switch to A's own nave camera and closes A's incoming audio gate, so A's wall shows A itself in silence

**prosecutor** (serious, machine): The Pi, switcher and gate machine is an ordinary live telematic link with a random per-direction mute, so a close neighbour already exists in networked performance, the Kriegsspiel umpire and live liturgy.

> The literal combination of a dice-ruled umpire box between two churches was not found. Its parts are well documented. Real-time two-site audio-video links for music are standard telematic practice, and the catalog already holds the Kriegsspiel and liturgy pairings with real-time-only. The Raspberry Pi switch-and-gate machine only routes two live feeds under a per-direction mute flag. That is a conventional video switcher with a random drop, so the design is not novel. The asymmetric unseen-cut idea is a close cousin of ordinary one-way dropouts in telematic performance. In those, one side hears silence and the performers have to work out the fault. Antiphony is a long-established two-choir form. The idea's novelty is therefore only the stacking of these known parts.

*Search: 18 results*

- [[iks-live-kriegsspiel-staff-command-napoleonic-battle-of-sedan]] (IKS Live - Kriegsspiel Staff Command - Napoleonic Battle of Sedan): A live Kriegsspiel with an umpire ruling what each separated party learns, so it already covers the umpire-mediated, real-time, hidden-information mechanism.
- [[voices-of-light]] (Voices of Light): A catalog work linking real-time-only with liturgy, so a liturgical live-only work already exists.
- [Telematic@Popsenteret: A Networked Music-Dance Performance](https://www.uio.no/ritmo/english/news-and-events/events/artistic-performances/2024/Telematic@Popsenteret/index.html): Documents two stages joined by live audio-video links where dropouts and jitter shape how performers perceive each other, which is the same medium as the idea's link.
- [Antiphon](https://en.wikipedia.org/wiki/Antiphon): Defines antiphonal psalmody as two choirs alternating, which is the liturgical call-and-response form the idea uses.
- [Telematic performance](https://en.wikipedia.org/wiki/Telematic_performance): Describes the field of live performance distributed across sites, including the latency and dropout problems the idea turns into a rule.

*Advocate rebuts:* I concede that telematic links, dropouts, antiphony and the umpire are each well known. The cited works do not hold the shape at issue, though. In telematic practice a dropout is an accident that both sides try to repair together. In the IKS live game the umpire rules troops on a map, not a sung rite. Voices of Light is a score to a silent film, not a link between two live congregations. What none of them does is rule each direction separately so that the cure lies with the one side that cannot see the fault. The revision adds something no dropout produces: the umpire substitutes the waiting church's own live image for its opponent. A network fault never shows you yourself in the other church's place. That substitution is the Kriegsspiel umpire's false report, made from live picture alone.

**skeptic** (serious, machine): HDMI switches cannot carry a live picture across a valley, and the IP link that could would buffer frames the real-time-only rule forbids.

> The machine is specified as two HDMI video switches carrying a live two-way picture between naves across a valley. HDMI over passive copper is reliable only to roughly 10-15 m, and a valley is hundreds of metres. Long-haul HDMI needs fibre extenders or an IP encoder/decoder on the Pi. An IP encoder adds tens to hundreds of milliseconds of buffering, which contradicts the real-time-only reading and the instant cut the rules depend on. The idea never names the transport that can cross the valley without buffering it.

*Advocate concedes:* Conceded. HDMI cannot cross a valley, and an IP codec would buffer frames, which breaks the card. The revision names the transport: line-of-sight analog 5.8 GHz FM video-and-audio links of the kind drone pilots use. They have no frame store and the delay is effectively zero. Switching is done locally at each nave by analog composite switches that choose between the incoming radio picture and the nave's own camera. Only the control bits cross the valley, over LoRa. Control latency delays when a switch flips, but it never buffers a frame of the rite.

**taste_critic** (serious, machine): Silence rendered as a black wall and a missing reply reads as a dropped video call, so the fog of war collapses into the familiar reflex of speaking louder and nothing strange or haunting is ever shown.

> Strip the Vespers and Kriegsspiel vocabulary and what remains is a two-way video call that drops out at random until someone shouts. The state machine is four states with a die roll and a loudness threshold, and the threshold is the whole game. Congregations will not experience fog of war. They will experience a bad connection, and everyone knows what to do with one: speak louder, wave, wait. Once a silent wall is read as an outage there is nothing to puzzle out. The 'discovery' is the oldest tech-support reflex there is. Nothing uncanny appears. A real uncanny version would let the faces on the far wall do something wrong, an answer arriving from a church that never sang, a response sung to a verse that was cut, or the lamps burning on after the office. Here every failure is only absence, a black wall and silence, and the machine never produces a wrong presence. It also takes liturgy to be only alternation, a turn-taking protocol. The valley, the dusk and the unbriefed congregants are staging for a mechanism that is a mute button with a dice roll. Meeting the finished thing would feel like a solemn demo of a network fault, with an ending (lamps off at the hour) that is the same on every run. It is clever as an explanation and flat as an experience: nothing is dreamed, nothing is mourned, and no one is haunted.

*Advocate concedes:* Conceded, and this is the better idea. A black wall reads as a dropped call, and the reflex fix is to shout. The revision makes every cut a wrong presence. The waiting church's wall switches, without a flicker of black, to its own live nave camera. People see a congregation in their own robes, standing mute, that moves when they move. Because Vespers is a fixed text, they can sing the response to a call they never heard, and the far church sings it back in perfect silence. That draws on liturgy as a known order you can keep alone, not just turn-taking. The ending still comes at the fixed hour, as the office demands. But it ends with each congregation looking at itself across a valley it can no longer reach, and which cuts led there differs every night. The mirror is still the live image of the nave, so the haunting comes from the link itself, not from a recording.

### 2. #3: A live, unrecorded nave intertitle requiem that cuts to each memorial name on pulses of phase-locked Rhythmicon rings 2, 3 and 5, adding a ring when the congregation begins 'Grant them eternal rest' before the next cut and dropping one when a name passes unanswered, because their answering crowds the dead into a polyrhythm whose narrowest gaps prayer cannot fill.

- **Ratings:** novelty 1571 · feasibility 1425 · promise 1555
- **Cards:** real-time only, Rhythmicon, liturgy
- **Lineage:** card swap (historical-artifact) of #13
- **Original:** A live intertitle requiem film whose name cuts speed up through harmonic subdivisions whenever a parish congregation answers 'Grant them eternal rest' in time, and fall back when names pass unanswered, over the real hours of its memorial battle, because the congregation's own diligence summons the dead faster until their prayer breaks, so complicity is felt rather than explained.
- **Machine:** A Raspberry Pi with a real-time clock module running, in software, a free-running three-ring phase-locked divider, the state machine and a band-limited onset detector. It drives a video projector of intertitle cards and a sine-tone synth into the church speakers, and it reads a nave microphone., starting in `dark`

  ```
  dark --zero_hour--> one_call / lamp_on, show_name, strike_h2
  one_call --response_onset--> one_answered
  one_call --downbeat--> one_call / show_name, strike_h2
  one_call --ring2_pulse--> one_call / show_name, strike_h2
  one_answered --downbeat--> two_call / show_name, strike_h2, strike_h3
  one_answered --ring2_pulse--> two_call / show_name, strike_h2
  two_call --response_onset--> two_answered
  two_call --downbeat--> one_call / show_name, strike_h2, strike_h3
  two_call --ring2_pulse--> one_call / show_name, strike_h2
  two_call --ring3_pulse--> one_call / show_name, strike_h3
  two_answered --downbeat--> three_call / show_name, strike_h2, strike_h3, strike_h5
  two_answered --ring2_pulse--> three_call / show_name, strike_h2
  two_answered --ring3_pulse--> three_call / show_name, strike_h3
  three_call --response_onset--> three_answered
  three_call --downbeat--> two_call / show_name, strike_h2, strike_h3, strike_h5
  three_call --ring2_pulse--> two_call / show_name, strike_h2
  three_call --ring3_pulse--> two_call / show_name, strike_h3
  three_call --ring5_pulse--> two_call / show_name, strike_h5
  three_answered --downbeat--> three_call / show_name, strike_h2, strike_h3, strike_h5
  three_answered --ring2_pulse--> three_call / show_name, strike_h2
  three_answered --ring3_pulse--> three_call / show_name, strike_h3
  three_answered --ring5_pulse--> three_call / show_name, strike_h5
  one_call --closing_hour--> ended / release_tones, lamp_cut
  one_answered --closing_hour--> ended / release_tones, lamp_cut
  two_call --closing_hour--> ended / release_tones, lamp_cut
  two_answered --closing_hour--> ended / release_tones, lamp_cut
  three_call --closing_hour--> ended / release_tones, lamp_cut
  three_answered --closing_hour--> ended / release_tones, lamp_cut
  ```

  - States: `dark`: Before zero hour: screen dark, church quiet.; `one_call`: Ring 2 alone cuts. A name is on screen, waiting for the response to begin.; `one_answered`: Ring 2 alone. The response began in time, so ring 3 joins after the next cut.; `two_call`: Rings 2 and 3 cut. A name is on screen, waiting for the response to begin.; `two_answered`: Rings 2 and 3. The response began in time, so ring 5 joins after the next cut.; `three_call`: Rings 2, 3 and 5 cut. A name is on screen in the crowded lattice, waiting for the response to begin.; `three_answered`: Rings 2, 3 and 5. The response began in time, so all three rings stay.; `ended`: Closing hour has passed: the lamp is cut and the sequence is over for good.
  - Inputs: `zero_hour`: The real-time clock reaches the war diary's recorded zero hour on the anniversary. This is also the first downbeat of the divider's minute.; `downbeat`: The software divider's minute downbeat (0 s), where rings 2, 3 and 5 all pulse together.; `ring2_pulse`: Ring 2's only other pulse, at 30 s in each minute.; `ring3_pulse`: Ring 3's off-downbeat pulses, at 20 s and 40 s in each minute.; `ring5_pulse`: Ring 5's off-downbeat pulses, at 12, 24, 36 and 48 s in each minute.; `response_onset`: Nave microphone onset detector. It fires on a rising, voiced energy onset in the 150 to 800 Hz band that stays at least 0.8 s above an adaptive floor tracking the decaying reverb, and starts more than 0.5 s after a cut. That is the congregation beginning its response. Coughs and falling reverb tails do not fire it.; `closing_hour`: The real-time clock reaches the war diary's recorded closing hour.
  - Outputs: `lamp_on`: Turns the projector lamp on.; `show_name`: Cuts to the next name intertitle in roll order.; `strike_h2`: Strikes a decaying sine at the 2nd harmonic of a low fundamental through the church speakers.; `strike_h3`: Strikes a decaying sine at the 3rd harmonic of the fundamental.; `strike_h5`: Strikes a decaying sine at the 5th harmonic of the fundamental.; `release_tones`: Silences all tones.; `lamp_cut`: Cuts the projector lamp for good.

**prosecutor** (serious, machine): Only the audience-sensed up/down feedback ladder over the Rhythmicon's fixed harmonic ratios is new, and it sits on a plain threshold state machine whose microphone cannot tell a congregation's response from nave noise.

> The literal combination (a congregation-responsive, three-state Rhythmicon-gated name projection) was not found. The parts exist separately. The Rhythmicon's mechanism is well documented: one period split into n phase-locked pulses, with the nth harmonic sounding on subdivision n. Liturgical real-time works are in the catalog (Antiphon, Voices of Light, Stairs 1 Geneva). Name-reading memorials exist as sound installations and animated name screens. The idea's novelty lies in the closed loop, where the microphone detects the response and moves the divider up or down. The Rhythmicon contributes only the fixed 2/7/16 harmonic ratios. The machine is a three-rung ladder with a mic threshold, which is a small step beyond a drum machine. That makes this a serious neighbour rather than a fatal duplicate. The 'unexplained complicity' rationale is the weakest point, because the Rhythmicon's own historical notes show it was always a fixed-ratio machine. The sensing is also fragile: an envelope follower in a reverberant nave cannot tell a congregation's response from coughing or the organ, or tell that the response is the right words.

*Search: 18 results*

- [The 'Rhythmicon' Henry Cowell & Leon Termen. USA, 1930](https://120years.net/the-rhythmiconhenry-cowell-leon-termenusa1930/): Documents the Rhythmicon, where each key pulses at n per period while sounding the nth harmonic, which is the exact divider-plus-harmonic mechanism the idea borrows.
- [Theremin's Harmonic Rhythmicon Videos](https://bouncemetronome.com/video-resources/harmonic-polyrhythms/theremins-harmonic-rhythmicon): Describes the same subdivision-n-sounds-harmonic-n mapping and shows that software recreations (Bounce Metronome Pro) of the 2/7/16-beat harmonic polyrhythms already exist.
- [[antiphon]] (Antiphon): A catalog work linking real-time performance and liturgy, so the live liturgical frame is not new.
- [[voices-of-light]] (Voices of Light): A catalog work linking real-time-only and liturgy, close on the liturgical/ritual-order side.
- [[stairs-1-geneva]] (Stairs 1 Geneva): A catalog work linking real-time-only and liturgy.
- [Vietnam War Sound Memorial](https://www.jpbellona.com/work/vietnam-war-sound-memorial/): A distant cousin: a long-duration memorial built around reading war dead's names, but fixed-media with no audience feedback.

*Advocate concedes:* Concede on sensing. An envelope follower waiting for the end of a crowd phrase in a stone nave cannot tell the response from coughs or reverb tails. The revision listens for the onset instead: a rising, voiced, band-limited event sustained for 0.8 s above an adaptive floor that tracks the decaying reverb. It asks only whether the congregation began before the next cut. On novelty, you are right that I used the Rhythmicon only to supply three numbers. The revision runs its real mechanism, three phase-locked rings sounding together, each pulse a separate input striking its own harmonic and the downbeat striking the active chord. The congregation's answering decides which rings may cut. That polyrhythm is what the Rhythmicon was for, and no name-reading memorial or catalog liturgical work does it.

**skeptic** (serious, machine): Nave reverberation of 3 to 5 seconds will smear the response's end past the 3.75-second pulse at 16 a minute, so the envelope follower never sees a clean finish.

> The machine's only feedback input is a nave microphone envelope follower that must decide when a crowd's 'Grant them eternal rest' has ended. Stone naves often have reverberation times of 3 to 5 seconds. At 16 names a minute the pulse interval is 3.75 seconds, so the response tail will still be ringing when the next pulse fires. The state machine then reads every answered name as unanswered and falls back, which collapses the ladder to slow_call. The idea's central claim that faithful answering speeds the dead depends on a detector the builder has never tested in a reverberant room. The builder's soundproofed studio cannot reproduce that acoustic, and commissioning in the parish means many evenings of on-site testing. The builder also has no method to separate the phrase from coughs, shuffling and other crowd noise.

*Advocate concedes:* Conceded. An end-of-phrase detector at 3.75-second intervals in 4 seconds of reverb would read every answer as a miss and collapse the piece on the night. Two fixes. First, detect the onset, which reverb barely smears, against a floor that follows the decaying tail. A falling tail never makes a rising voiced onset, and coughs fail the 0.8 s sustain test. Second, the densest lattice's narrowest gap is now 4 s and occurs only twice a minute, while the other gaps run 6 to 12 s. Commissioning still means evenings in the actual nave with volunteers, and I will budget for that rather than pretend the studio suffices.

**taste_critic** (serious, machine): The Rhythmicon harmonics collapse into a three-rung speed ladder with a rising beep, which is a rhythm-game difficulty curve wearing a war memorial, so the mechanism is decoration and the moral is plainly legible.

> Strip the language and the machine is a three-rung speed ladder: answer on time and names come faster, miss and they slow. That is a rhythm-game difficulty curve (DDR, Guitar Hero) with a war memorial skinned over it. The Rhythmicon's harmonic subdivision, the one strange thing in the cards, only supplies the numbers 2, 7 and 16 and a sine tone climbing in pitch. A parishioner would never feel those as harmonics. They would hear a beep that gets higher as the names speed up, which is just a game's escalation cue. The three-state, two-way ladder is also too simple to produce the uncanny. Once the congregation works out that answering speeds things up, the 'unexplained feedback' collapses into a known rule, and rote pious compliance fills the nave while the names tick by. The thing is built to be felt as complicity, but it presents as a tidy mechanical moral: your diligence harms the dead. That moral is the explanation the idea claims to spare us, only delivered through a mechanism instead of a caption. The finished piece would be a solemn room full of people being gently gamified, the lamp cut at the end as a closing flourish, and the harmonic series reduced to a pitch ramp. It is a dutiful, earnest allegory, with no dream-logic, no absurd glitch, no real vertigo of the dead crowding in, and it gets forgotten the way a clever exhibit is.

*Advocate concedes:* Conceded. Switching one subdivision at a time under a rising sine was a difficulty curve, and the harmonics were only a pitch ramp. The revision stacks rings instead of swapping them. Answering in time does not simply make the names faster. It makes them irregular: clusters, breaths, a symmetric lattice around the half-minute. Prayer then fails at fixed cracks in that lattice, not at a point of tiredness. Each cut strikes its own ring's overtone, and each downbeat sounds the chord of whoever is still being prayed for. That chord thins as men pass unprayed. There is no score to chase and no legible 'answer less' rule, because the failures come from arithmetic the congregation can feel but not count.

### 3. #6: A chapel response board, a hymn-board frame with a spinning slit drum behind its window, that holds a painted mouth open and trembling from the instant the officiant's call ends until the congregation answers, because the gap the order of service treats as nothing becomes a live, visible wait only the room can close.

- **Ratings:** novelty 1447 · feasibility 1628 · promise 1508
- **Cards:** real-time only, zoetrope, liturgy
- **Lineage:** reworking of #14
- **Original:** A tabletop four-band zoetrope beside a chapel's sung Evensong whose slit mask switches between a breathing mouth, one singing mouth, a gaping mouth and a crowd of mouths as the officiant calls and the people answer, because synchresis makes the congregation hear their live responses come out of painted lips that gape silently when no one answers.
- **Machine:** Arduino Nano inside the board's case reading two envelope followers on analog pins: one from a laryngeal throat-contact mic worn by the officiant, one from a boundary mic on the nave floor. A MOSFET switches a DC gearmotor turning the slotted drum on a lazy-susan bearing, and a hobby servo moves the window mask vertically., starting in `dormant`

  ```
  dormant --power_switch--> breathing / drum_spin, mask_closed
  breathing --call_start--> calling / mask_single
  breathing --power_switch--> dormant / drum_stop
  calling --call_end--> waiting / mask_held
  calling --power_switch--> dormant / drum_stop
  waiting --answer_start--> answering / mask_chorus
  waiting --call_start--> calling / mask_single
  waiting --power_switch--> dormant / drum_stop
  answering --answer_end--> breathing / mask_closed
  answering --call_start--> calling / mask_single
  answering --power_switch--> dormant / drum_stop
  ```

  - States: `dormant`: Board window dark and drum still, before or after the service; `breathing`: Closed mouth breathing in the window, during readings, hymns and pauses; `calling`: One mouth sings while the officiant's own voice sounds; `waiting`: The call has ended with no answer yet, and the mouth hangs open and trembles without sound for exactly as long as the room is silent; `answering`: Many mouths sing while the room's answer sounds
  - Inputs: `power_switch`: Verger's toggle switch at the foot of the pillar, flipped at the start and end of the service; `call_start`: The officiant's throat-contact mic, which hears only the wearer's own vocal folds, crosses its envelope threshold; `call_end`: The officiant's throat-contact envelope stays below threshold for 0.6 s, long enough to ride over breaths inside a versicle; `answer_start`: The nave boundary mic crosses its threshold while the throat-contact mic is quiet, so the sound is the room and not the officiant; `answer_end`: The nave boundary mic stays below threshold for 1.2 s after an answer
  - Outputs: `drum_spin`: Starts the gearmotor turning the board's drum at a steady 12 frames per second past the slits; `drum_stop`: Stops the drum motor; `mask_closed`: Servo slides the mask to show the closed, breathing mouth strip in the window; `mask_single`: Servo slides the mask to show the single singing mouth strip in the window; `mask_held`: Servo slides the mask to show the mouth frozen open and trembling; `mask_chorus`: Servo slides the mask to show the strip of many overlapping singing mouths

**prosecutor** (serious, machine): A voice-driven zoetrope that makes painted mouths appear to speak a live voice is already patented and published by Disney; only the servo-mask band switching and the Evensong setting are new.

> Disney Research's interactive zoetrope (US7940370, US7940371, US8139197) already uses a microphone and a volume detector to steer a spinning zoetrope in real time. It makes painted or figurine faces appear to speak live voices, and it is described as capable of aperiodic, interactive behavior. That covers the core device: a live-voice-driven zoetrope that makes a mouth seem to produce the room's sound. The catalog entry for interactive zoetrope rotomation is the same work. What remains is a swap in how the input chooses a loop. Disney steers the strobe timing or lighting, and this idea instead moves a servo mask between four strips. The inputs are officiant and congregation mic envelopes, and the setting is Evensong. That is a three-way threshold state machine with a liturgical skin, so it is a close neighbour rather than an exact match. The synchresis rationale is also not new, since the Disney talking-face zoetrope depends on the same effect. The catalog also holds liturgy-plus-real-time works (Antiphon, Voices of Light), and Théâtre Optique covers live-driven zoetrope-like animation.

*Search: 9 results*

- [[interactive-zoetrope-rotomation]] (Interactive zoetrope rotomation): Catalog entry for the same Disney patent: a zoetrope whose animation is controlled live by the user's voice through a microphone.
- [US7940371B2 - Interactive zoetrope for animation of solid figurines and holographic projections](https://patents.google.com/patent/US7940371B2/en): Audio-controlled zoetrope whose faces track voice volume in real time, so a mouth appears to speak the live voice.
- [US20110286065A1 - Interactive zoetrope](https://patents.google.com/patent/US20110286065): Describes a zoetrope that picks among animation sequences from live microphone input, with speech recognition for more characters.
- [An interactive zoetrope for the animation of solid figurines and holographic projections](https://www.researchgate.net/publication/220721571_An_interactive_zoetrope_for_the_animation_of_solid_figurines_and_holographic_projections): Academic write-up of the interactive zoetrope, with a talking ping-pong-ball face driven by a live speaker and aperiodic behavior.
- [[antiphon]] (Antiphon): Live or real-time work tied to liturgical call-and-response material; it covers the liturgy side of the pairing.

*Advocate concedes:* Conceded. Disney's interactive zoetrope already makes a painted or sculpted mouth appear to speak a live voice through a mic and volume detector, and my original pitch rested on exactly that synchresis effect. The revision leaves that territory twice over. The thing made is now a liturgical response board that borrows the slit drum, not a talking zoetrope. Its states also follow turn-taking rather than lip-sync, and its main image, the mouth held open from the end of the call until the room answers, is driven by the absence of sound between two parties. Disney's device has no notion of an owed reply. Antiphon and Voices of Light cover liturgy in real time, but not a board that makes the gap between versicle and response a visible object.

**skeptic** (serious, machine): Two envelope followers on a Nano measure loudness, not speaker identity, so officiant and congregation cannot be told apart in a shared nave.

> The machine's only voice test is amplitude: whichever envelope follower is louder wins. In a chapel nave, reverberant and shared, a lapel mic and a floor mic hear the same room, so a lone officiant can out-level a full congregation, and a few front-row voices can out-level the officiant. The Nano's 2 KB of SRAM and analog envelope followers cannot do speaker identification, and the 1.5 s silence timer will also misfire on the normal pauses inside versicles. The mask would switch on loudness, not on who is speaking, so the 'calling' and 'answering' states the idea depends on cannot be trusted to mean what it says.

*Advocate concedes:* Conceded, and the fix is in the hardware. Comparing a lapel mic with a floor mic in a reverberant nave is a loudness contest, not speaker identity. The revision gives the officiant a laryngeal throat-contact mic, which hears the wearer's own vocal folds through the skin and barely hears the room. 'Officiant is sounding' becomes a reliable binary with no speaker identification on the Nano. The congregation is defined as room sound while the throat mic is quiet, so no level comparison is needed. Each signal gets its own hold time: 0.6 s on the throat mic, so breaths inside a versicle don't end the call, and 1.2 s on the room mic for the end of the answer. The misfiring shared 1.5 s silence timer is gone.

**taste_critic** (serious, machine): A threshold-triggered switch between four fixed loops cannot produce synchresis, since the mouths never track the voices, so the uncanny ventriloquism is claimed while a sound-reactive picture-swapper is built.

> The idea has a lovely image at its center: a painted mouth gaping open in silence when no one answers. But the machine reduces it to a four-position volume switch. Two envelope followers feed a five-state machine, and that machine only picks which of four fixed strips shows. Nothing the congregation does shapes the picture beyond loud/quiet and who is louder. The mouths never match anyone's syllables, pitch or timing. So the synchresis claim, that people hear their responses come out of the lips, is asserted and not built. Synchresis needs tight audiovisual coupling, and a mask that flips after a 1.5 s silence timer and a threshold crossing has none. The 'crowd singing out of step' strip is by design out of sync with the actual voices. What you would meet is a spinning drum on a side table that swaps between four loops while people pray. It reads as a lighting cue or a VU-meter with faces, not an uncanny ventriloquism. The best beat, the unanswered call and the trembling open mouth, is also the one that fires least often in a well-rehearsed Evensong, since congregations answer on cue. The rest of the time it is a drum alternating 'one mouth' and 'many mouths' in step with the service structure, which anyone could have predicted. This is the familiar sound-reactive installation: loudness triggers pre-drawn states, and the novelty is the zoetrope costume. The cards are only juxtaposed, call-and-response mapped onto band-switching, and the liturgy contributes nothing but its two input labels. The silent gaping mouth is the one real idea, and it is buried under a switchboard.

*Advocate concedes:* Conceded: threshold switching among four fixed loops cannot deliver synchresis, and claiming it did was the weak spot. The revision drops the ventriloquism claim and builds around the silent gaping mouth you identified. Your point that it would rarely fire is fixed by entering the held state the instant the officiant's voice stops instead of after a timeout. Every versicle now passes through the open, waiting mouth: a flicker in a crisp service, a visible hang in a weekday Evensong of six people. Liturgy is no longer two input labels. Its structure of an owed answer is what the board measures and shows, and placing it where the hymn board hangs makes it read as part of the order of service, not a gadget beside it.

## The rest, by promise

| # | Idea | Novelty | Feasibility | Promise | Outcome | Lineage |
|---|---|---|---|---|---|---|
| 5 | A voice-stepped strobe lamp for antiphonal sung Vespers that walks a pendulum censer, frozen in the dark, one notch through its arc for every syllable sung, forward for decani and back for cantoris, because stroboscopic sampling turns the psalm's own prosody, its rushing reciting tone, its pause at the asterisk, its uneven verses, into the censer's visible motion. | 1473 | 1518 | 1494 | revised | reworking of #14 |
| 10 | A live, unrecorded cinema projection that replays a town's strike afternoon at 1:1 time on a Kriegsspiel map, where two rival local papers' clippings fight for districts by Reisswitz's odds dice and each won district raises the winner's odds for the next clash, because a town's record was built by partisan papers whose early advantages compounded. | 1504 | 1478 | 1423 | revised | reworking of #4 |
| 11 | A century-delayed lycra news sheet in the town cinema foyer that shows today's issue from exactly one hundred years ago only where pressed, magnifying from headlines to fine-print notices as the push deepens, with the type warping around the hand, because the morgue lets us skim a century the town lived one day at a time. | 1371 | 1586 | 1416 | revised | card swap (historical-artifact) of #4 |

## Lineage

Note: role files changed since the parent run (prosecutor, skeptic, taste_critic, advocate, judge), so carried debates used older prompts.

## Not ranked

- #2 not debated (advocate: invalid after retry: machine: reskin: The machine is Kriegsspiel's orderly mechanism (dispatch, ride timer, die decides arrival or loss, re-send on loss) with the messages renamed as versicles and responses, and the only input choices (line_a vs amen_a) just end a fixed alternating sequence.): A two-room live film of Evensong whose versicles and responses ride as Kriegsspiel orderlies, each sung line opening, after a ride time and an interception die, a live feed of the singing room, because with nothing recorded the answer never arrives as words, only as the sight of the other congregation silently waiting for theirs.
- #4 not debated (advocate: model call failed: no usable answer for defense_draft (stop reason: max_tokens)): A live, unrecorded two-screen street film in which two stalking camera operators see each other only through a line-scrambled feed, keyed by chance sightings whose range picks a full or half key and whose courier delay can let it expire, because rotating keys make every glimpse of the rival visibly perishable.
- #7 not debated (advocate: model call failed: no usable answer for defense_draft (stop reason: max_tokens)): A punched-tape lantern for a parish Office of the Dead that cuts one binary hole into a looping tape for each answered 'Grant them eternal rest', its brushes addressing frames of a soldier who begins laid flat, because half-punched codes point to wrong poses, so prayers for rest first jolt the body into disorder, then make it walk.
- #8 not debated (advocate: model call failed: no usable answer for defense_draft (stop reason: max_tokens)): A five-strip garden zoetrope whose drawn robin perches, sings, takes off, flies and lands only when live dawn-chorus onsets and real birds arriving at and leaving the feeder pick his next strip, because a zoetrope can only loop one cycle and real birds supply the branching sequence of moves that makes him seem alive.
- #9 not debated (advocate: invalid after retry: machine: artifact_as_subject: The subject is a screened, live replay of a historic microfilm reel, so the thing made is the archive artifact itself being screened.): A live microfilm-reader film that replays the town's flood night at 1:1 time, releasing the local paper's reports onto the cinema screen only when an audience-dispatched Kriegsspiel courier could have ridden back with them, because Kriegsspiel's founding lesson was that command lives on late news, and the paper was that night's slowest courier.

## Judge health

Pairs judged in both orders. How often the idea shown as A won:

- novelty: A won 17 of 30 (57%); 2 of 15 pairs split between the two orders
- feasibility: A won 15 of 30 (50%); 0 of 15 pairs split between the two orders
- promise: A won 19 of 30 (63%); 6 of 15 pairs split between the two orders

Critique severities (this run's debates):

- prosecutor: fatal 0, serious 6, minor 0
- skeptic: fatal 0, serious 5, minor 0
- taste_critic: fatal 0, serious 6, minor 0

Defense outcomes: defended 0, revised 6, withdrawn 0

Prior-art search: 6 of 6 prosecutions with results, 0 with errors, 19 citations

## Provenance

- Generation: `generations/2026-12-02-round-7-literal.yaml` (sha256 `6549b1419153`)
- Git commit: `dd3432bcdd36979c40ab81b836f06fb710b72888`
- Tournament seed: 7
- Catalog at start: `addb50bc5d09`
- Started: 2026-12-02T13:43:33.969471+00:00
- Stop reason: finished
- Roles: prosecutor `875fd83a0330`, skeptic `02c91d691676`, taste_critic `35f2b6ae593e`, advocate `d8d6e64b5c99`, judge `6912eed7650e`
- Usage: 467,634 in / 115,704 out tokens, 19 searches
- Estimated cost: $3.46 of a $4.89 budget
