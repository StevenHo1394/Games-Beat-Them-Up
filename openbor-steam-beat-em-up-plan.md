# OpenBOR Steam Beat-'Em-Up — Development Plan for Coding-Agent Review

**Status:** Revised after coding-agent review; gated OpenBOR spike, not yet committed to full production  
**Date:** 2026-12-22  
**Working title:** *Metro Vice '94* (placeholder title)  
**Engine candidate:** OpenBOR  
**Primary target:** Steam on Windows, with Steam Deck/Linux as the second target  
**Genre:** 2D side-scrolling beat-'em-up in the tradition of *Final Fight*, *Streets of Rage*, and *Double Dragon*  
**Core promise:** A fast, stylish, highly replayable 1990s anime-inspired street-brawler that is fun within 30 seconds and still interesting after 30 hours.
**First deliverable:** A playable `v0.1` baseline on Ho's development machine, not merely a written feasibility report.  
**Production philosophy:** No rush and no hard deadlines. Quality, fun, artistry, and Ho's own enjoyment come before schedule pressure. Estimates are for planning and scope control, not promises or crunch triggers.

---

## 1. Purpose of this document

This plan is for Ho's coding agent to review and then implement in small, playable increments.

The coding agent should not start by building the full game, but it also should not return only a written report. The first version must be playable so Ho and the coding agent have a concrete baseline for judging controls, combat feel, art direction, and OpenBOR suitability.

### 1.1 Required first playable baseline: v0.1

The first deliverable is **v0.1 — Playable Baseline**, running on Ho's development machine.

Minimum v0.1 content:

- Launches directly into the game or a simple title/start screen.
- One playable hero with original or legally safe placeholder art.
- One short scrolling street stage or arena section lasting roughly 2–5 minutes.
- At least three enemy types or behaviour variants.
- Movement in the belt-scrolling playfield.
- Light attack combo.
- Jump and jump attack.
- Player health, enemy hit reactions, game-over state, stage-clear state, pause, quit, and restart.
- Keyboard controls documented on screen or in README.
- Basic controller input tested if a controller is available on the development machine; full remapping is not required for v0.1.

Explicitly **not required** for v0.1: two-player co-op, grabbing/throwing, weapons, special moves, control remapping, Steamworks, Linux/Steam Deck build, final packaging, cloud saves, or polished menus. Those belong to the later spike gate or vertical slice. Do not delay the first playable baseline for them.
- No copyrighted sprites, music, sounds, names, or stage art, even as placeholders.

The art may be rough in v0.1, but the game must be genuinely playable. A menu, empty stage, non-interactive demo, or report without a runnable build does not satisfy this requirement.

### 1.2 Playable on the development machine

Yes: v0.1 must be playable on the actual development machine used by Ho/coding agent.

Before or during the baseline work, the coding agent must record:

- Operating system and version.
- CPU architecture.
- Compiler/toolchain versions.
- OpenBOR commit hash.
- Exact dependency installation steps.
- Exact build command.
- Exact run command.
- Whether the build is native, cross-compiled, or run through compatibility tools.
- Known warnings, missing features, and performance problems.

The repository must provide a simple documented workflow, ideally one build command and one run command, for example:

```text
./tools/build-dev.sh
./tools/run-dev.sh
```

or the Windows equivalent:

```text
tools\build-dev.bat
tools\run-dev.bat
```

The coding agent must verify the result by actually launching the game on the development machine and playing through the baseline stage. It should provide Ho with:

- Build/run instructions.
- A screenshot or short gameplay capture.
- Controls list.
- Known issues.
- A short review of whether OpenBOR still looks suitable.

Steam account access, Steam Direct payment, and Steamworks approval are **not** required for v0.1. Steam integration is investigated separately during the spike; local playability comes first.

Milestone 0 should be focused and evidence-based, but Ho does not want rushed work or hard deadlines. It stops when this checklist is complete:

- [ ] Known OpenBOR commit pinned.
- [ ] Development machine, OS, architecture, and toolchain recorded.
- [ ] First build and run commands confirmed or exact blocker identified.
- [ ] Locations/approach identified for movement, jump, light combo, health, enemy reactions, pause, quit, restart, stage-clear, and game-over.
- [ ] Smallest task list produced that ends in a playable scene.
- [ ] Decision recommended: proceed with OpenBOR v0.1, pivot, or stop.
- [ ] Unknowns listed, with Phase B items explicitly deferred until Phase A is playable.

Do not begin Steamworks, final packaging, custom remapping UI, or Linux/Steam Deck builds during Milestone 0.

### 1.3 Review responsibilities

Alongside v0.1, the coding agent should:

1. Verify that OpenBOR is technically suitable for a commercial Steam release.
2. Identify the smallest vertical slice that proves the game is fun.
3. Estimate implementation effort and major risks.
4. Recommend whether to proceed with OpenBOR, switch to Godot, or stop.
5. Produce a concrete implementation plan with milestones, acceptance tests, and stop/go gates.

The immediate deliverable is therefore **a playable v0.1 baseline plus a concise review/feasibility report**, not the full game and not a report alone.

### 1.4 Milestone 0 execution record

Milestone 0 was executed on 2026-12-22.

**Verdict:** Proceed with an OpenBOR v0.1 baseline, with direct-launch, save-location, Steamworks, and Linux/Steam Deck work deferred to Phase B.

**Development machine evidence:**

- Windows 10 Pro, OS build 10.0.26300, 64-bit.
- Lenovo THINKPAD-X395.
- AMD Ryzen 5 PRO 3500U with Radeon Vega graphics.
- 16 GB RAM.
- Native x64 environment.
- Windows PowerShell 5.1.
- Git 2.54.0 on Windows.
- MSYS2 UCRT64 was installed for the OpenBOR toolchain.
- UCRT64 GCC 16.2.0.
- UCRT64 CMake 4.5.2.
- UCRT64 Ninja 1.13.2.
- UCRT64 Git 2.56.1.

**OpenBOR pin recommendation:**

- Spike commit: `541e59c5525b22f706c2d0260831fe07b7ab8b2e`
- Commit date: 2026-11-11.
- Commit subject: "Use stable merge sort for sprite queue".
- This commit is on `master` and is not a tagged release.
- Pin the commit in a project-owned fork or submodule after v0.1 repository setup, and do not follow unreviewed upstream changes during production.

The latest stable-looking tag visible in the upstream tag list is `v7533`, but it is significantly older and would unnecessarily exclude the current CMake and build-system changes. The pinned master commit is the better reproducibility candidate for the spike, subject to retesting and a clean fork once the repository structure is created.

**Build evidence:**

OpenBOR was cloned into the session workspace and configured natively with the UCRT64 toolchain. The clean Release build reached a successful executable link with this command:

```text
MSYSTEM=UCRT64 C:\msys64\usr\bin\bash.exe -lc \
  "export PATH=/ucrt64/bin:/usr/bin:/bin; \
   cd /c/Users/longi/.copilot/session-state/84b3cc23-5fc4-42a3-8412-f8ca222053c9/files/openbor && \
   rm -rf build-m0 && \
   cmake -S . -B build-m0 -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_WIN=ON -DTARGET_ARCH=AMD64 '-DCMAKE_C_STANDARD_LIBRARIES=-liconv' && \
   cmake --build build-m0 --parallel"
```

The build succeeded with GCC 16.2.0 and CMake 4.5.2. The `-liconv` standard-library setting was required for the current MSYS2 SDL2-compat package and must be captured in a pinned build script or CMake patch. It is an environment/linkage finding, not evidence of a source-code defect in the game.

Packaged Windows executable produced:

```text
C:\Users\longi\.copilot\session-state\84b3cc23-5fc4-42a3-8412-f8ca222053c9\files\openbor\engine\releases\WINDOWS\OpenBOR-x64.exe
```

**Launch evidence:**

The executable was launched from its Windows release directory. It remained responsive with an OpenBOR window titled `OpenBOR` and was stopped by exact process ID after the smoke test. This proves only that the engine executable launches on the development machine. It does **not** prove a v0.1 module, direct packaging, or a game-owned application identity.

**Source findings relevant to v0.1:**

- Desktop builds use CMake and produce `engine/releases/WINDOWS/OpenBOR-x64.exe`.
- Desktop startup checks for PAKs in `Paks/`. If exactly one PAK is found, the module-selection menu is skipped.
- The desktop SDL startup path has command-line handling for only a few engine arguments; direct PAK launching is not established by this source review for Windows.
- The direct-launch packaged-build acceptance test remains a Phase B task.
- On desktop builds, save/settings paths come through `./Saves/`, PAK paths come through `./Paks/`, and logs/screenshots use relative engine directories. This is not a suitable per-user Steam save location as-is.
- Source currently shows SDL joystick hot-plug events and up to four joystick ports, but remapping, Steam Input glyphs, hot-plug reliability, and disconnect/reconnect behavior remain untested.
- No Steamworks SDK integration is present in the inspected source.
- OpenBOR is BSD-3-Clause. Copyright/license notices and the prohibition on contributor-name endorsement must be retained in source and binary distributions.

**Milestone 0 checklist:**

- [x] Known OpenBOR commit pinned for review.
- [x] Development machine, OS, architecture, and toolchain recorded.
- [x] A clean Windows build and run command confirmed.
- [x] Movement, jump, combo, health, enemy reactions, pause, quit, restart, stage-clear, and game-over code locations identified broadly enough to create v0.1 tasks.
- [x] The smallest playable task list produced below.
- [x] Recommendation recorded: proceed with OpenBOR v0.1.
- [x] Steamworks, Linux/Steam Deck, remapping, saves/cloud, direct packaging, and co-op deferred to Phase B.

**Smallest v0.1 implementation sequence:**

1. Create the game repository layout and add OpenBOR as a project-owned fork/submodule at the pinned commit.
2. Add a Windows build script that installs or verifies UCRT64 dependencies and applies the proven CMake build command.
3. Add a run script that launches the release executable from its working directory.
4. Package one original `metro-vice-94.pak` containing no copyrighted assets.
5. Add one original hero model, idle, walk, light-combo, jump, and jump-attack assets.
6. Add one short scrolling stage and camera/player bounds.
7. Add three enemies with distinct but simple behaviours.
8. Implement player health, enemy hit reactions, pause, restart, quit, stage-clear, and game-over.
9. Document keyboard controls and test basic controller input if hardware is available.
10. Launch the build on the development machine, capture one screenshot or short gameplay clip, and verify a complete stage or game-over.

**Phase B unknowns, intentionally deferred:**

- A game-owned executable identity and direct-launch packaged build.
- Per-user Windows/Linux save, settings, log, and screenshot locations.
- Steamworks architecture, SDK redistribution, achievements, cloud saves, overlay, Rich Presence, and leaderboards.
- Steam Input versus SDL input, glyphs, remapping, hot-plugging, disconnect/reconnect, and two-player controller join.
- Display/scaling behavior and Steam Deck verification.
- Linux build and CI.
- Commercial packaging, dependency licensing, and legal notice output.

---

## 2. Product vision

### 2.1 One-sentence pitch

> Fight through a crime-ridden fictional American city in 1994 as three original anime-style heroes, using martial arts, street weapons, arcade food, breakable scenery, and two-player co-op chaos to break a gang syndicate district by district.

### 2.2 Why this concept

The market already has many retro beat-'em-ups. A generic “tough guys fight gangs in a city” game is not enough.

The differentiators should be:

- **1990s anime/arcade identity:** Bold outlines, cel-style shading, exaggerated proportions, saturated colours, dramatic speed lines, big hair, denim, leather, neon signs, CRT/arcade presentation, and the street-gang atmosphere of early-1990s arcade brawlers. Capture the vibe of *Final Fight* without copying its characters, city, story, names, art, music, or stage layouts.
- **Food as gameplay:** Recover health by finding roast turkey, pizza, burgers, soda, and other classic arcade food hidden in crates, barrels, phone booths, and trash cans.
- **Street-object combat:** Use lead pipes, baseball bats, chains, knives, bottles, traffic cones, trash-can lids, and other street weapons.
- **Classic arcade length:** A normal first clear should take roughly 45-60 minutes, comparable to a 1990s beat-'em-up playthrough. Individual stages should be satisfying in 6-10 minutes without padding.
- **Co-op first:** Local two-player co-op should be treated as a headline feature, not an afterthought.
- **Readable arcade combat:** Big sprites, clear silhouettes, strong hit reactions, generous combo windows, and enemies that telegraph dangerous attacks.
- **Modern quality of life:** Remappable controls, controller support, Steam Deck support, achievements, cloud saves, difficulty options, training mode, and accessibility settings.

### 2.3 Target player

Primary audience:

- Players who enjoyed *Streets of Rage 4*, *TMNT: Shredder's Revenge*, *River City Girls*, *Final Fight*, *Double Dragon*, and similar games.
- Steam Deck players who want a game that works well in short sessions.
- Players who grew up with 1990s arcade cabinets, anime OVAs, Saturday-morning action cartoons, and VHS-era martial-arts films.
- Co-op players looking for a couch game that does not require a long tutorial.

Secondary audience:

- Retro arcade fans.
- Players interested in 1990s anime, martial arts, retro arcade art, and synth/funk soundtracks.
- Speedrunners and score-attack players, if ranking and timer systems are implemented well.

### 2.4 Design pillars

Every feature should support at least one of these pillars:

1. **Immediate fun:** The player should punch, throw, break something, and defeat several enemies within the first minute.
2. **Impact:** Every hit should feel heavy through animation, sound, hit-stop, screen shake, particles, and enemy reaction.
3. **Variety without bloat:** New enemies, weapons, hazards, and stage gimmicks should appear regularly, but systems should remain easy to understand.
4. **Replayability:** Score ranks, unlockable characters, alternate routes, difficulty levels, survival mode, boss rush, and co-op should encourage repeat runs.
5. **1990s anime character:** Characters, locations, fashion, signs, music, portraits, and cutscenes should feel like an original early-1990s anime/arcade production, not a modern mobile game and not a direct copy of *Final Fight*.
6. **Respect for the player's time:** No grinding, no mandatory daily tasks, no manipulative retention mechanics. “Addictive” means satisfying combat and “one more run” replay value, not compulsion loops.

### 2.5 Ho's quality bar

Ho has been a gamer for over 40 years. The first and most important test is simple: **the game must please Ho and give him a good time**.

This is not a disposable content product. It should be treated as a crafted art piece: coherent 1990s anime presentation, satisfying combat, memorable stages and bosses, strong music, and the feeling that every screen was made with care.

Reference playthrough length:

- A normal first clear should feel comparable to a classic 1990s arcade beat-'em-up: roughly **45-60 minutes** for a typical player, depending on difficulty, continues, and co-op.
- A skilled repeat clear may be shorter, roughly **35-50 minutes**.
- Individual stages should feel substantial but not padded, roughly **6-10 minutes** each.
- Replay value should come from mastery, characters, ranks, difficulty, secrets, and co-op, not from stretching one run with filler.

If a feature makes the game longer but less enjoyable, cut it. If taking more time materially improves combat feel, animation, stage identity, or boss quality, take the time.

The 45-60 minute reference must be measured, not forced. From vertical slice onward, record automatic stage timing, total run time, continue count, deaths, difficulty, character, solo/co-op, and completion state. If playtesting shows padding or repetition, cut filler even if the run becomes shorter; do not add waves merely to hit a duration number.

---

## 3. Why OpenBOR is being considered

OpenBOR repository:

- https://github.com/DCurrent/openbor
- Licence: BSD 3-Clause
- Current supported platforms listed by the project: Windows, Linux, macOS, and Android
- The project describes itself as a royalty-free sprite-based side-scrolling engine optimised for beat-'em-ups such as *Double Dragon*, *Streets of Rage*, and *Final Fight*.
- It includes native support for controls, movement, combat, grabbing, throwing, blocking, AI, levels, audio, menus, saving, local multiplayer, and a C-like scripting language.
- Desktop builds use CMake 3.22 or newer. Windows builds are documented through MSYS2 UCRT64; Linux builds use CMake/Ninja and SDL2-related dependencies.

### 3.1 Advantages

- Purpose-built for the genre.
- Mature combat, enemy AI, level, animation, and scripting systems.
- Avoids spending months recreating basic beat-'em-up mechanics.
- BSD licence permits commercial use, subject to retaining copyright and licence notices and not using contributor names for endorsement.
- Sprite workflow fits the intended art style.
- Local multiplayer is already a core use case.
- The engine is open source, so Steam-specific changes can be made in a fork if necessary.

### 3.2 Risks and unknowns

The coding agent must investigate these before recommending full production:

1. **Steamworks integration:** OpenBOR does not appear to provide built-in Steam achievements, cloud saves, rich presence, leaderboards, or Steam Input integration. These may require changes to the C/C++ engine fork.
2. **Packaging:** The final product must launch as one polished game, not as an engine menu where the player selects a module/PAK file.
3. **Save locations:** Saves, settings, logs, and screenshots must go to appropriate per-user locations, not necessarily beside the executable.
4. **Controller support:** Xbox, PlayStation, Nintendo-style, generic SDL controllers, hot-plugging, remapping, and Steam Deck controls must be tested.
5. **Display support:** Fullscreen, borderless window, aspect ratios, integer scaling, filtering, refresh rates, ultrawide monitors, and Steam Deck resolution must behave correctly.
6. **Build reproducibility:** Windows and Linux/Steam Deck builds must be reproducible from a clean checkout.
7. **Dependency licensing:** SDL2, libpng, libvorbis, libogg, libvpx, zlib, fonts, and every bundled library must be inventoried.
8. **Asset licensing:** Most existing OpenBOR modules use copyrighted sprites, music, characters, or sounds. None of those assets may be used in the commercial game.
9. **Tooling:** The team must confirm that character, level, animation, and script iteration is fast enough for a small team.
10. **Online co-op:** Native online multiplayer, four-player co-op, and Workshop are out of scope for launch. Steam Remote Play Together may be tested as an optional feature, but must not be marketed as native online co-op.
11. **Long-term maintenance:** The project must pin a known-good OpenBOR commit and avoid depending on unreviewed upstream changes during production.
12. **Commercial precedent:** The coding agent should check whether comparable original-IP OpenBOR games have shipped commercially and what packaging problems they encountered.

### 3.3 Non-negotiable legal rule

The commercial game must contain only:

- Original art, animation, music, sound, writing, and code created for this project; or
- Third-party material with a documented commercial licence compatible with Steam distribution.

Forbidden without explicit written licence:

- Capcom, Sega, SNK, Nintendo, Konami, Bandai Namco, or other company sprites.
- Characters, names, logos, music, sound effects, stage art, fonts, or dialogue from existing games, films, manga, or anime.
- Assets extracted from existing OpenBOR modules.
- “Placeholder” copyrighted assets in any public demo, trailer, screenshot, Steam page, or release build.

Every asset must be recorded in an asset-provenance register with creator, source, licence, date acquired, and permitted use. The release process must block builds containing assets with missing licence/provenance records or known copyrighted material.

---

## 4. Proposed game structure

### 4.1 Story setup

In the fictional city of Bayport, a gang syndicate has divided the districts among its lieutenants and turned the streets into its private territory. After the syndicate burns down their community gym to force a land sale, three fighters take the fight through downtown, the subway, the docks, and the syndicate tower.

Tone:

- Energetic, heroic, and slightly over-the-top.
- Early-1990s anime OVA and arcade-cabinet tone: dramatic poses, bold colours, punchy dialogue, and clear heroes and villains.
- Short cutscenes and banter; story should never block the action for long.
- Original city, gangs, characters, names, signs, music, and story. No direct copies of *Final Fight* or other existing properties.

### 4.2 Playable characters

Launch target: **three playable characters**, plus one unlockable character if schedule permits.

#### Ryo — street martial artist

- Balanced character.
- Fast punch combo, flying kick, shoulder charge.
- Special: spinning hurricane kick.
- Beginner-friendly.

#### Mika — roller-derby fighter

- Fast, mobile, lower damage.
- Fast movement, sliding attacks, and aerial combos.
- Throws enemies into other enemies.
- Special: high-speed spin kick and wall bounce if technically feasible.

#### Bruno — ex-heavyweight boxer

- Slow, powerful, high health.
- Grapples, headbutts, body slams, and devastating hooks.
- Special: earthquake punch or clothesline rush.
- Best for players who enjoy crowd control.

#### Unlockable character candidate

- A mysterious masked wrestler with suplexes, dropkicks, and crowd-pleasing taunts.
- Only add if animation and balancing capacity exists.

Each character needs a distinct silhouette, movement speed, combo rhythm, throw, special move, strengths, weaknesses, and co-op role. Palette swaps do not count as separate characters.

### 4.3 Core combat

Required player actions:

- Walk in eight directions within the belt-scrolling playfield.
- Light attack combo.
- Heavy attack or launcher.
- Jump and jump attack.
- Grab, knee/headbutt, and directional throw.
- Weapon pickup, weapon attack, weapon throw, and weapon breakage.
- Dodge, roll, or backstep.
- Special move using meter, health, or a hybrid resource.
- Ground attack against knocked-down enemies, if it does not create degenerate loops.
- Taunt or character-specific expressive action, mainly for co-op fun and score style.
- Co-op revive or rescue mechanic.
- Optional team attack when both players grab or strike the same enemy.

Combat feel requirements:

- Input buffering so combos feel responsive.
- Clear attack startup, active, and recovery phases.
- Hit-stop on heavy hits and finishers.
- Enemy flash, knockback, launch, bounce, and wall/object impact reactions.
- Screen shake scaled by impact, with an accessibility option to reduce or disable it.
- Distinct sounds for whiff, light hit, heavy hit, block, weapon break, throw impact, and KO.
- Enemies should not all attack simultaneously without warning. Use an attack-token or aggression system.
- Dangerous attacks must be telegraphed by animation, sound, colour, or icon.
- Player should usually understand why they were hit.

### 4.4 Enemy design

Launch target: **10–14 enemy types**, built from a smaller number of animation rigs where sensible.

Examples:

1. Street punk — basic combo fodder.
2. Knife runner — fast dash attack, low health.
3. Bottle thrower — ranged pressure.
4. Chain fighter — mid-range sweeping attacks that control space.
5. Street wrestler — armoured grapples and body slams.
6. Roller skater — circles the player and attacks from behind.
7. Construction worker — slow overhead attacks and armour.
8. Fake security guard — baton combos and grab escape.
9. Gang recruiter — calls reinforcements and buffs allies.
10. Sumo-sized brawler — grabs and body-slams.
11. Biker — charges across the screen and can be knocked off the motorcycle.
12. Elite syndicate fighter — faster, blocks, counters, and uses weapons.

Enemy rules:

- Each enemy must change player decision-making.
- Recolours must have different behaviour, not only more health.
- Enemy introductions should be staged so players learn one threat at a time.
- Difficulty should come from combinations and aggression, not inflated health bars.
- Bosses and elites need readable phases and recovery windows.

### 4.5 Stages

Launch target: **six stages**, each with a distinct visual identity and at least one gameplay gimmick.

1. **Downtown Slums** — neon signs, phone booths, trash cans, tutorialised first fight, falling sign hazard.
2. **Subway and Underground Arcade** — moving trains, turnstiles, arcade cabinets, dense crowds, breakable props.
3. **Bayport Docks** — containers, cranes, forklifts, oil drums, biker enemies, dockside miniboss.
4. **Red-Light District and Rooftops** — bars, theatres, fire escapes, rooftop wind and laundry lines.
5. **Industrial Zone** — warehouses, conveyor belts, steam vents, construction hazards, elite gang fighters.
6. **Syndicate Tower** — luxury lobby, elevator fight, executive offices, rooftop helipad, final boss.

Optional alternate route:

- Underground fight club or amusement-park branch in Stage 3 or 4.
- Alternate route should reward replay without requiring a completely separate campaign.

### 4.6 Bosses

Launch target: **six boss or miniboss encounters**.

Boss design requirements:

- Memorable silhouette and personality.
- At least two phases or a clear escalation.
- Attacks that use the stage.
- Adds/reinforcements used sparingly.
- No long invulnerable cutscene phases.
- Fair recovery windows after major attacks.
- Co-op scaling that does not simply multiply health excessively.

Example bosses:

- Chain-wielding gang lieutenant.
- Roller-derby queen who uses speed and arena hazards.
- Masked wrestler who grapples and throws players into scenery.
- Biker gang leader with motorcycle charges.
- Syndicate enforcer in construction gear.
- Crime boss and bodyguard as the final encounter.

### 4.7 Modes

Launch modes, in priority order:

1. **Arcade/Story Mode:** Six stages, solo or local two-player co-op.
2. **Stage Select:** Replay completed stages for score and ranks.
3. **Survival Mode:** Endless waves in one arena with escalating combinations.
4. **Boss Rush:** Fight bosses back-to-back with limited healing.
5. **Training Mode:** Dummy controls, move list, damage display, input display if feasible.
6. **Daily/Weekly Challenge:** Only if it can be done locally with seeded modifiers; no server dependency.

Possible post-launch modes, only after launch quality is proven:

- Roguelite “Night Run” with random stage order and temporary upgrades.
- Additional character or stage DLC.

Four-player co-op, native online co-op, and Workshop are not launch or assumed post-launch features. Reopening any of them requires a separate feasibility, moderation/IP, and support plan.

### 4.8 Replay and “one more run” systems

Use positive replay incentives:

- Stage rank: D, C, B, A, S.
- Score based on combos, time, damage taken, weapon use, food found, and destructibles.
- Unlockable character, costumes, gallery art, music player, and stage modifiers.
- Difficulty levels: Rookie, Street, Arcade, and Nightmare or similarly themed names.
- Character-specific clear badges.
- Co-op clear badges.
- Hidden food, collectibles, and alternate routes.
- Challenge list: clear without healing, finish with a weapon, defeat a boss without taking damage, etc.
- Steam achievements tied to meaningful accomplishments.

Avoid:

- Energy timers.
- Daily login pressure.
- Random paid rewards.
- Excessive grinding for basic moves.
- Unlocks that make the game pay-to-win or deliberately frustrating.

---

## 5. Scope tiers

### 5.1 v0.1 playable baseline and technical spike

Planning estimate only: the baseline and spike may take a few weeks of focused work depending on availability and findings. Ho does not want a hard deadline. Treat v0.1 completion and spike-gate completion as separate checkpoints. This is a gated spike, not approval to build the six-stage game.

#### Phase A — v0.1 core baseline

Goal: first playable build as the next concrete milestone after Milestone 0, without rushing or skipping verification.

- Playable build on Ho's actual development machine, with exact build/run commands.
- One original hero using legally safe placeholder art.
- One short scrolling stage.
- Three enemy types or behaviour variants.
- Movement, light combo, jump/jump attack, enemy hit reactions, player health, pause, restart, quit, stage-clear and game-over states.
- Keyboard controls; basic controller input if hardware is available.

#### Phase B — separate technical-spike gate

Phase B is a **separate gate** and does **not** block delivery of the first playable Phase A/v0.1 build. Only after Phase A is playable and Ho has tried it, test the production risks:

- Clean Windows build from a pinned OpenBOR commit.
- Steam Deck/Linux build if hardware or a suitable Linux environment is available; otherwise record the exact blocker and test plan.
- Local two-player co-op stability.
- Controller hot-plugging and display-mode tests.
- Save/settings in a readable per-user location.
- Direct-launch packaging test under a game-owned application identity.
- Licence and dependency inventory.
- Steamworks architecture investigation and, if feasible without derailing the spike, a small proof of concept. A documented design with unresolved items clearly marked is acceptable at this gate; pretending Steamworks is solved is not.

Direct-launch acceptance test:

- Starting the packaged executable must show the game's own title/start screen or enter the game directly.
- The player must not see an OpenBOR console, module/PAK chooser, test menu, engine splash, or developer file picker.
- The executable/window/taskbar identity must belong to the game, not present as a generic engine launcher.
- Quitting from the game must return cleanly to desktop/Steam without leaving a module menu behind.

Phase A completion evidence:

- Ho can launch and play the baseline on the development machine.
- Ho completes the stage or reaches game over without developer intervention.
- Ho makes an explicit repeat-play decision. Preferred evidence is at least one voluntary complete replay, or a clear written/recorded statement that he wants to play again after fixes.
- Known combat-feel problems are listed separately from technical blockers.

Baseline/spike success criteria:

- Ho can build or launch v0.1 on the development machine by following the README.
- Ho can play from start to stage-clear or game-over without developer intervention.
- No copyrighted placeholder assets.
- Clean build can be reproduced from documentation.
- Direct-launch test passes.
- Co-op, controller, display, and save-location tests pass, or failures are documented with severity and estimated fix cost.
- Steamworks architecture is identified, including SDK redistribution/packaging constraints.
- No blocker requires widespread OpenBOR engine changes.

Stop/pivot rule: pause and reassess Godot if evidence shows OpenBOR cannot produce a direct-launch packaged build, requires widespread engine changes for basic Steam/controller/save support, or makes combat/art iteration unpleasant enough to threaten quality. Time alone is not the trigger; cost, complexity, and quality risk are.

### 5.2 Vertical slice

Planning estimate only: duration depends heavily on art capacity, iteration quality, and Ho's feedback. No hard deadline. The slice is done when it is genuinely enjoyable and representative, not when a calendar date arrives.

Content:

- One polished playable character.
- Four enemy types.
- One complete stage lasting 8–12 minutes.
- One miniboss or boss.
- Two-player local co-op.
- Title screen, character select, HUD, pause, options, results screen.
- Original music and sound effects for the slice.
- Steam achievements and cloud-save path working in a test build.
- Controller, keyboard, fullscreen, and Steam Deck checks.

Purpose:

- Prove the game is fun.
- Establish final art quality and animation counts.
- Measure production speed.
- Create material for a Steam page, trailer, demo, and playtesting.

Vertical-slice gate — measurable pass/fail criteria:

Test with Ho first, then at least eight external players who did not build the slice where practical. Include a mix of genre veterans, casual players, keyboard/controller users, solo/co-op players, and different display/device setups. Record results rather than relying on general impressions. Ho's own enjoyment is a required gate, not a substitute for external testing.

Pass requires all of the following. A failed criterion may be waived only through a written exception naming the failed metric, evidence, reason, risk, and what will change before production.

- Median time to understand movement and basic attacks: **2 minutes or less** without developer coaching.
- At least **70%** say they want to replay the stage or play another stage immediately.
- At least **70%** rate hit impact/combat feel as satisfying on a simple 1–5 scale, with median score at least 4.
- No critical progression blocker, soft-lock, crash, or save corruption in the test sessions.
- Stable 60 FPS on the target hardware defined in section 7.6, measured with frame-time logging rather than eyeballing.
- Co-op can be started by two players without developer intervention.
- No asset has missing licence/provenance or known copyright risk.
- Measured art, implementation, and balancing throughput supports the proposed launch scope within the agreed budget and quality bar, or scope is reduced before production.

Report every percentage with its numerator and denominator, for example 6/8 rather than only 75%. Eight players is a useful directional sample, not statistical proof; include a short confidence note and do not overclaim.

Evaluate genre veterans and casual players separately for time-to-understanding and combat satisfaction. A strong veteran result must not hide casual-player confusion, and casual accessibility must not hide veteran complaints about shallow combat.

Also collect qualitative feedback on enemy fairness, co-op chaos, art distinctiveness, and wishlist/buy intent at the proposed price. Qualitative praise does not override failed measurable gates.

If the slice is not fun, do not solve the problem by adding more stages. Fix combat, animation, sound, enemy behaviour, and pacing first.

### 5.3 Minimum viable Steam launch

Provisional launch scope, to be confirmed only after v0.1, spike, vertical-slice, and measured art-production results:

- Three playable characters.
- Six stages.
- 10–14 enemy types.
- Six boss/miniboss encounters.
- Solo and local two-player co-op.
- Three difficulty levels.
- Arcade/story, stage select, survival, boss rush, and training modes.
- English and Traditional Chinese localisation.
- Steam achievements, cloud saves, controller support, Steam Deck support.
- In-game Settings menu with full keyboard and controller remapping for each player.
- Accessibility options for screen shake, flash intensity, difficulty, and input assistance where feasible.

Suggested price hypothesis:

- **US$14.99–US$19.99**, depending on polish, content length, co-op quality, and comparable Steam titles.
- Do not price like a disposable mobile game if the product has six polished stages and strong co-op.
- Do not price above US$24.99 unless content and production values clearly justify it.

### 5.4 Stretch goals and explicit exclusions

Possible stretch goals only after launch scope is stable:

- Fourth playable character.
- Alternate routes.
- Additional voice barks and animated cutscenes.
- Additional localisations beyond English/Traditional Chinese.
- Roguelite run mode.

Explicitly out of scope for the launch plan:

- Four-player co-op.
- Online co-op.
- Steam Workshop.

Remote Play Together may be tested as an optional Steam feature, but it must not be marketed as native online co-op unless testing proves it works well. Workshop requires a separate moderation, IP, security, and support design.

### 5.5 Scope-cut order

If budget, art production, or quality risk requires scope reduction, cut in this order:

1. Survival, boss rush, training, and unlockable systems before the core combat loop is established.
2. Alternate routes and unlockable character.
3. Leaderboards and rich presence if they require disproportionate engine changes.
4. One or two stages if measured art production is slower than the vertical slice predicts.
5. Additional localisations beyond English/Traditional Chinese.

Do not cut controller support, direct-launch packaging, save reliability, licence compliance, or basic accessibility to preserve extra content.

---

## 6. Art and animation plan

Art is the largest production risk. Code is not the bottleneck; character animation is.

### 6.1 Visual direction

Recommended style:

- Large, readable 2D sprites with 1990s anime proportions.
- Bold outlines, cel-style shading, strong silhouettes, dramatic hair/clothing shapes, and expressive portraits.
- Saturated arcade colour palette with neon highlights against darker streets.
- Hand-drawn or carefully produced pixel-art sprites based on an original anime art bible; avoid inconsistent AI-generated sprites and avoid tracing or closely imitating existing characters.
- Backgrounds detailed enough to sell a 1990s anime city, but not so busy that enemies disappear.
- Characters should remain readable at Steam Deck size.

The coding agent and artist must agree on:

- Internal resolution.
- Sprite scale.
- Character height in pixels.
- Background layer sizes.
- Palette rules.
- Animation frame rates.
- File naming.
- Sprite-sheet or individual-frame workflow.
- Palette-swap method.
- Effects style.
- UI font and Traditional Chinese font licensing.

### 6.2 Animation budget

The following is a planning estimate, not a promise. The artist and coding agent should revise it after the vertical slice.

Per playable character:

- Idle: 4–6 frames
- Walk: 8 frames
- Run/dash: 6–8 frames
- Light combo: 10–16 frames
- Heavy attack: 6–10 frames
- Jump, fall, land: 5–8 frames
- Jump attack: 4–6 frames
- Grab and throw: 8–14 frames
- Weapon attacks: 8–16 frames
- Special: 10–18 frames
- Hurt, knockdown, get up: 8–14 frames
- Block/dodge: 4–8 frames
- Victory, taunt, defeat: 8–16 frames

Estimated total: **90–150 finished frames per playable character**, excluding effects and costume variants.

Per regular enemy:

- Idle, walk, attack, hurt, knockdown, get up, death, special behaviour.
- Estimated total: **35–70 frames per enemy**.

Per boss:

- Estimated total: **80–160 frames**, depending on phases and unique attacks.

Production warning:

- Three heroes, twelve enemies, and six bosses may require roughly **1,200–2,200 character frames**, before backgrounds, props, effects, UI, portraits, and marketing art.
- Reusing body templates, sharing hurt/knockdown animations, and designing enemies around common rigs can reduce cost, but must not make every character look identical.
- AI image generation may help with concept exploration, but final sprites need consistent anatomy, timing, silhouettes, and cleanup by a human artist. Steam AI-content disclosure requirements must be checked if generative AI is used in shipped assets.

### 6.3 Measure before locking scope

Before committing to six stages and 10–14 enemies, produce and time:

- One hero character rig/template.
- One complete hero attack set.
- One complete enemy with idle, walk, attack, hurt, knockdown, get-up, and death animations.
- One background segment at final quality.
- One effects set for hits, knockdown, and weapon/food pickup.

Record calendar time, active work time, finished frames, revision count, cleanup time, implementation time, balancing time, defect count, and defect-fix time. Finished frames per day alone is misleading because a low frame count may hide heavy cleanup, integration, or balancing. Multiply measured end-to-end throughput by the remaining frame/background count, then add contingency for revisions, integration, balancing, marketing art, and quality iteration.

If measured throughput cannot support the provisional scope, reduce stages/enemies/bosses before production. Do not keep the scope and hope art becomes faster later.

### 6.4 Backgrounds and props

Each stage needs:

- Far background layer.
- Midground buildings/signs.
- Playfield floor.
- Foreground occluders used sparingly.
- Breakable props.
- Food and weapon pickups.
- Animated signs, rain, steam, lights, traffic, or crowd details.
- Boss arena variation.

Backgrounds should support gameplay readability:

- Enemy feet and shadows must be visible.
- Hazards need clear warning colours.
- Pickups must stand out.
- Foreground objects must not hide attacks.

### 6.5 Audio

Required audio:

- One memorable main theme.
- Stage music loops.
- Boss music.
- Menu and results music.
- Character attack, hurt, throw, and victory barks.
- Enemy barks.
- Impact sounds with variation to avoid repetition.
- Weapon, food, UI, crowd, rain, traffic, and stage ambience.
- Short English/Japanese-style battle cries only if they fit the original characters and are recorded or licensed properly; avoid imitation of existing voice performances.

Music direction:

- Early-1990s arcade energy mixed with funk, synth, rock, hip-hop breaks, and city ambience. Original compositions only; do not imitate specific copyrighted tracks.
- Avoid copying melodies from existing films or games.
- Loops must be seamless and not fatiguing.

---

## 7. Technical architecture

### 7.1 Repository strategy

Recommended structure:

```text
metro-vice-94/
  README.md
  docs/
    design/
    production/
    licensing/
    steam/
    testing/
  engine/
    openbor/              # pinned fork or submodule
    patches/              # documented local engine changes
  game/
    data/                 # OpenBOR module data
    assets-src/           # layered/source art and audio projects
    assets-export/        # exported game-ready assets
  tools/
    build/
    packaging/
    validation/
    asset-pipeline/
  steam/
    depots/
    store-assets/
    achievements/
  tests/
    smoke/
    playtest/
  LICENSES/
    openbor.txt
    dependencies/
    assets.csv
```

The coding agent should recommend whether OpenBOR should be:

- A Git submodule pointing to a project-owned fork.
- A vendored copy with patch files.
- A separate repository consumed by the game repository.

Requirements:

- Pin exact commit hash.
- Document every engine modification.
- Keep upstream changes isolated where possible.
- Never commit Steamworks SDK files if redistribution is not permitted.
- Never commit private keys, Steam credentials, signing certificates, or personal data.
- Use Git LFS or another documented large-file strategy if binary assets become large.

### 7.2 Engine modification policy

Prefer configuration and OpenBOR scripting over engine changes.

Engine changes are justified only for:

- Steamworks integration.
- Packaging and direct launch.
- Save/settings paths.
- Controller and display fixes.
- Accessibility options.
- Bug fixes.
- Performance problems.
- Features that cannot be implemented safely through scripting.

Every engine change needs:

- Reason.
- Files changed.
- Test performed.
- Risk of upstream merge conflict.
- Whether it should be contributed back upstream.

### 7.3 Steamworks integration

Steamworks is a separate native-integration investigation, not an assumed OpenBOR feature. During the spike, compare at least these architectures:

1. **Native integration in the OpenBOR fork:** Steamworks C++ API linked into the engine, with script-to-native event bridges for achievements/stats.
2. **Game-owned native launcher/wrapper:** A small executable owns Steam initialisation, launch identity, and possibly achievement/cloud communication, then starts the OpenBOR runtime.
3. **Hybrid:** Wrapper handles launch/identity; engine fork handles in-game callbacks, overlay, input, and stats.

For each option, document:

- How achievements and stats are triggered from gameplay/scripts.
- Whether Auto-Cloud is sufficient or Remote Storage API is required.
- Steam Input versus SDL controller handling, including glyphs and remapping.
- Overlay compatibility.
- Rich presence and leaderboards cost.
- SDK file handling, redistribution terms, build-machine setup, and what must not be committed to Git.
- Behaviour when Steam is absent, offline, or launched outside Steam.
- Windows/Linux packaging differences.
- Maintenance cost when updating OpenBOR upstream.

Decision order:

1. During the spike, compare architectures and identify SDK redistribution/packaging constraints.
2. Choose one candidate architecture at the spike gate.
3. Before production commitment, implement a small test covering Steam initialisation, one achievement/stat, overlay behaviour, and the chosen save-sync method.
4. If the test fails or estimate is disproportionate, explicitly defer the affected Steam features rather than carrying them as vague launch promises.
5. Maintain a non-SDK test build/configuration that launches cleanly offline or without the Steam client. Achievements, cloud, rich presence, and Steam Input features must disable or emulate safely without blocking solo/local play, corrupting saves, or showing misleading errors.

A documented wrapper design is acceptable only if it includes a feasible implementation estimate, owner, packaging test plan, and no unresolved SDK redistribution ambiguity.

Do not promise achievements, cloud saves, glyphs, rich presence, or leaderboards until the chosen architecture is prototyped or explicitly deferred.

The coding agent should design and, where feasible, prototype:

- Steam API initialisation and shutdown.
- Graceful behaviour when Steam is not running.
- Achievements and stats.
- Steam Cloud through Auto-Cloud or Remote Storage.
- Steam Input and controller glyphs where feasible.
- Overlay compatibility.
- Rich Presence, such as “Stage 3 — Bayport Docks, Co-op”.
- Leaderboards for survival and score attack, if anti-cheat expectations are modest.
- Steam Deck detection and default settings.
- Remote Play Together testing.

Important questions for review:

1. Should Steamworks code live directly in the OpenBOR fork?
2. Is a small native launcher/wrapper safer?
3. How will achievement events pass from OpenBOR scripts to native code?
4. How will the game behave in a non-Steam build for testing?
5. How will save files be versioned and migrated?
6. How will cloud conflicts be handled?
7. Which Steam features are launch requirements and which are optional?

### 7.4 Engineering infrastructure and release controls

Required before production scales:

- CI for Windows and Linux builds from a clean checkout.
- Automated smoke test that launches the packaged build, reaches title/gameplay, and exits cleanly where automation permits.
- Build identifier/version visible in logs and preferably in an options/about screen.
- Dependency locking/pinning and documented toolchain versions.
- Crash logging/dump strategy that does not collect personal data without disclosure.
- Clean-install, upgrade, uninstall, and reinstall tests.
- Release branch/tag process and Steam Depot upload automation or documented manual procedure.
- Asset-validation script that fails the build/release check when assets lack provenance/licence records or match a denylist of known copyrighted material. The denylist only catches known assets; it complements, and never replaces, the provenance register and final manual asset audit.
- Pre-release compliance checklist covering OpenBOR/dependency notices, asset licences, font licences, music/sound licences, Steam AI-content disclosure, and store-page claims.

The asset register must be a release gate, not passive documentation.

### 7.5 Platforms

Launch priority:

1. Windows 10/11 64-bit.
2. Linux/Steam Deck.
3. macOS only if build, signing, notarisation, and support costs are acceptable.

Do not promise macOS, consoles, mobile, or online play until separately costed.

### 7.6 Performance targets

Target hardware classes to define and test:

- **Minimum Windows target:** Windows 10/11 64-bit, quad-core CPU comparable to Intel Core i5-8400 / AMD Ryzen 5 2600, 8 GB RAM, integrated graphics comparable to Intel UHD 630 / AMD Vega-class iGPU, SSD storage.
- **Recommended Windows target:** Modern quad-core or better CPU, 16 GB RAM, discrete or recent integrated GPU capable of stable 1080p60 for 2D sprite workloads.
- **Steam Deck target:** Steam Deck LCD/OLED class hardware at 1280x800.
- **Development machine:** Record exact OS, CPU, GPU, RAM, display, and controller used for v0.1 verification.

These are planning targets to be revised after profiling. Do not claim minimum-spec support until tested on comparable hardware or a defensible equivalent.

- Stable 60 FPS on modest integrated graphics.
- Steam Deck target: 1280×800, 60 FPS during normal combat, with frame-time logging. Target average frame time at or below 16.7 ms and investigate repeated spikes above 25 ms.
- Stage loading target: under 5 seconds on Steam Deck internal storage for normal stage transitions, unless a longer load is justified and measured.
- Steam Deck suspend/resume must return to a playable state without corrupted input, audio, or save data.
- Controller hot-plugging and disconnect/reconnect must not require restarting the game.
- Record battery/thermal behaviour during a 30-minute Deck session if hardware is available; do not claim Deck verification from desktop Linux alone.
- Fast loading between stages.
- No long black screens.
- Support 1280×800 Steam Deck display.
- Support 1920×1080 as primary desktop target.
- Correct behaviour at 16:10, 16:9, 21:9, and windowed sizes.
- Optional integer scaling and CRT/filter effects, off by default if they harm readability.
- No mandatory internet connection for solo/local co-op.

### 7.7 Save and settings

Save data should include:

- Story progress.
- Unlocked characters, stages, costumes, and modes.
- Best score, rank, and time per stage/character/difficulty.
- Settings: display, audio, controls, accessibility, language.
- Achievement-related local stats if needed.

Requirements:

- Versioned save format with explicit schema version.
- Schema migration tests from each supported older version.
- Atomic write strategy where practical: write temporary file, validate, then replace.
- Backup of last known-good save and recovery from corrupted/truncated save.
- Settings separate from progress where practical.
- Cloud ownership and conflict policy defined before cloud implementation:
  - Local save is authoritative while playing; Steam Cloud synchronises between sessions.
  - On launch, compare schema version, save revision counter, timestamp, playtime/progress markers, and checksum.
  - If one save is clearly newer and valid, use it and preserve the replaced copy as a backup.
  - "Materially different" means different unlocked stages/characters, different story progress, or divergent best-score/rank records that cannot be merged safely.
  - If saves are materially different and neither is clearly newer, preserve both, expose a simple in-game choice with date/progress summary, and remember the decision. Do not prompt on every launch.
  - Settings conflicts should prefer the most recent valid settings and must not block gameplay.
- Steam Auto-Cloud or Remote Storage paths tested on Windows and Linux/Steam Deck, including upload, download, offline play, conflict, and corrupted-cloud-file cases.
- No saves written into the Steam installation directory if that creates permission or cloud problems.

---

## 8. Controls and accessibility

### 8.1 Default controls

Keyboard and controller must both be fully usable, including menus.

Suggested controller layout:

- Left stick/D-pad: move
- X/Square: light attack
- Y/Triangle: heavy attack
- A/Cross: jump
- B/Circle: dodge/roll
- LB/L1: grab or weapon interaction, if not automatic
- RB/R1: special
- Start: pause
- Back/View: taunt or player join prompt

The final layout must be playtested. Do not copy a layout blindly if OpenBOR conventions or player expectations suggest a better one.

### 8.2 Settings menu and key mapping

The game must have its own clearly labelled **Settings** function, reachable from the title screen and pause menu. Do not rely on players editing configuration files or discovering a hidden engine menu.

OpenBOR already includes control-configuration functionality, so the coding agent must first verify what the pinned version provides and whether it can be exposed cleanly inside the game's own presentation. Reuse it if it meets the requirements below; customise or replace it if it exposes engine/module menus, loses bindings, or cannot support the Steam release properly.

Settings must include, as applicable by milestone:

- **Controls:** separate Player 1 and Player 2 keyboard and controller mapping for movement, light attack, heavy attack, jump, dodge/roll, grab/interact, special, pause, confirm, and cancel.
- Press-a-key/button capture with cancel option.
- Conflict detection: warn before assigning one input to two actions, and never leave pause/confirm/cancel unusable without a recovery path.
- Reset controls to defaults.
- **Display:** fullscreen/borderless/windowed, resolution/scaling, and filter options if shipped.
- **Audio:** music, sound effects, and voice volume.
- **Gameplay/accessibility:** difficulty, screen shake, flash intensity, subtitles/text, and language.
- Settings persist between launches in the per-user settings location and survive normal game updates.

Milestone expectation:

- **Phase B, after Phase A is playable:** verify OpenBOR's built-in control setup, document how Ho accesses it, and test remapping at least attack/jump/pause with persistence after restart. Do not let custom Settings/remapping work delay the first playable baseline. If exposing the built-in setup cleanly is trivial, it may be included earlier, but it is not a Phase A blocker.
- **Vertical slice:** polished in-game Settings menu with keyboard/controller remapping, reset defaults, display/audio options, and persistence tests.
- **Launch:** full Settings menu reachable by keyboard and controller, localised in English/Traditional Chinese, readable on Steam Deck, and tested with controller disconnect/reconnect.

### 8.3 Accessibility

Launch targets, each requiring an implementation milestone and pass/fail test rather than a store-page promise:

| Feature | Milestone | Pass/fail test |
|---|---|---|
| Settings menu and remappable keyboard/controller | Built-in control setup verified in Phase B; polished Settings menu by vertical slice | Player can open Settings from title/pause, remap attack/jump/pause for each player, resolve conflicts, reset defaults, restart game, and bindings persist; screenshot/video evidence retained |
| Music/SFX/voice volume | Vertical slice | Each slider audibly changes only its category and persists |
| Screen-shake intensity | Vertical slice | Off/low/high settings visibly change shake without affecting gameplay timing |
| Flash intensity reduction | Alpha | Reduced setting lowers hit-flash intensity in test scene |
| Difficulty selection | Alpha | Each difficulty changes enemy aggression/health/continue rules as documented |
| Infinite continues on lower difficulty | Alpha, if OpenBOR logic supports it cleanly | Player can continue repeatedly on lowest difficulty; higher difficulties enforce stated limit |
| Enemy telegraphs | Vertical slice | Short recorded test shows dangerous attacks; external testers identify them before impact at an agreed success rate |
| Colour-independent danger cues | Alpha | Greyscale screenshots retained as evidence; danger remains readable without colour |
| Pause in solo mode | v0.1 | Pause stops gameplay and resume does not drop inputs or desync audio |
| Steam Deck text size | Alpha | HUD/menu text readable at 1280x800 without UI overflow |
| Subtitles/text for important voice lines | Beta | Screenshot/video evidence shows story/instruction voice lines with matching text in launch languages |

---

## 9. Localisation

Launch languages:

- English
- Traditional Chinese

Later candidates:

- Simplified Chinese
- Japanese
- Korean
- Spanish
- French
- German

Requirements, milestones, and tests:

- Before content production: string extraction plan identifying where UI, dialogue, achievements, and controller prompts live, and how translators receive/return strings.
- Before Alpha: no hard-coded user-facing strings in scripts where localisation is expected; automated or manual scan must find none in launch UI paths.
- Before Alpha: Traditional Chinese font licence reviewed and recorded; font renders all launch UI characters without missing glyphs.
- Before Alpha: Traditional Chinese UI overflow test passes on title, pause, options, HUD, results, and achievement text at desktop and Steam Deck resolutions.
- Before Beta: English and Traditional Chinese playthroughs completed without untranslated launch strings.
- Jokes and slang should be adapted naturally for each language.
- Important voice lines need subtitles/text equivalents if voice is used for story or instructions.
- Steam page, achievements, and controller prompts should be localised for launch languages.
- Do not promise additional languages until string extraction and font/UI tests pass.

---

## 10. Production milestones

### Milestone 0 — Coding-agent review and playable-baseline plan

Deliverables — only what is needed to build v0.1:

- Pinned known OpenBOR commit.
- Development machine, OS/architecture, and toolchain recorded.
- First build/run commands confirmed, or exact blocker identified.
- Implementation locations/approach for movement, jump, combo, health, enemy reactions, pause, quit, restart, stage-clear, and game-over.
- Smallest task list ending in a playable scene.
- Unknowns list, with Steamworks, final packaging, custom remapping UI, co-op, saves/cloud, controllers beyond basic input, and Linux/Deck explicitly deferred to Phase B.
- Recommendation: proceed with OpenBOR v0.1, pivot to Godot, or stop.

Gate: checklist complete, Ho approves v0.1 scope, then implementation starts. No mandatory deadline. The coding agent should not wait for perfect art before delivering v0.1, and should not rush review quality to meet an artificial date.

### Milestone 1 — v0.1 playable baseline and technical spike

Deliverables:

- Playable v0.1 on Ho's development machine.
- README with exact build/run commands and controls.
- Screenshot or short gameplay capture proving the baseline runs.
- Clean Windows build; Steam Deck/Linux build if available, otherwise documented blocker and test plan.
- Direct-launch packaged test game passing the acceptance test in §5.1.
- Basic combat stage.
- Two-player co-op test after the solo core loop works.
- Controller and display tests.
- Steamworks architecture report and proof of concept if feasible.
- Licence/dependency inventory.
- Updated production estimate based on observed spike throughput.

Gate evidence:

- Phase A: Ho can play v0.1 locally, completes the stage or reaches game over without developer intervention, and makes an explicit repeat-play decision. Preferred evidence is at least one voluntary complete replay; otherwise record Ho's clear decision and the fixes required before replay.
- Phase B is separate and does not retroactively block the first playable build. Its findings must be classified as:
  - **Hard blockers:** production must not start until resolved. Examples: cannot direct-launch, cannot build reproducibly, controller/save basics broken, licence risk unresolved, or combat iteration cost/quality risk demonstrated to be unacceptable.
  - **Resolved uncertainties:** documented with acceptable cost, owner, and implementation milestone.
  - **Deferred integrations:** explicitly outside launch scope, with store-page claims adjusted accordingly.

Hard-blocker closure rule: a blocker closes only after the fix is implemented, retested, and recorded with owner, evidence, remaining risk, and affected milestone. Terms such as "widespread engine changes" or "fundamentally unpleasant" must be tied to demonstrated implementation cost, affected systems, playtest evidence, or quality risk, not used as vague labels.

If hard blockers require disproportionate engine changes or threaten quality, reassess Godot before continuing.

### Milestone 2 — Vertical slice

Deliverables:

- One hero, four enemies, one stage, one boss/miniboss.
- Polished combat feel.
- Original art, music, and sound for the slice.
- Title, character select, HUD, pause, options, results.
- External playtest report.
- Trailer-quality capture.

Gate: Measurable vertical-slice criteria in §5.2 pass, including replay intent, learning time, stability, performance, licence cleanliness, and measured art throughput. If not, revise combat/art/pacing or reduce scope before expanding content.

### Milestone 3 — Production alpha

Deliverables:

- Three heroes playable in rough but mechanically representative form.
- Enough stage/boss data to test start-to-finish progression, save transitions, co-op join/continue, boss states, stage-clear/game-over flow, and unlock persistence.
- Enemy and boss mechanics implemented sufficiently to expose missing systems; rough art must not hide absent grabs, throws, weapons, specials, hazards, or boss phases.
- Peripheral modes delayed unless needed to test core systems.
- Save/unlock system working.
- Steam achievements defined.

Gate: Full game flow can be completed start to finish in rough form, and remaining work is mainly content, art, balancing, and polish rather than unknown mechanics. Six-stage scope must be reconfirmed using actual frame counts plus implementation and balancing time.

Stop rule: if major mechanics such as throws, weapons, co-op revive, or boss reactions require a second engine-wide rewrite, pause content production and reassess architecture before adding more stages, enemies, or modes.

### Milestone 4 — Content complete / beta

Deliverables:

- Final art and animation for launch scope.
- Final music and sound.
- Localisation complete.
- Difficulty balancing.
- Steam page, capsule art, screenshots, trailer.
- Demo or Steam Next Fest build if timing is suitable.
- Closed beta feedback incorporated.

Gate: No placeholder assets, no known progression blockers, no major controller/display bugs.

### Milestone 5 — Release candidate

Deliverables:

- Steam build uploaded through SteamPipe.
- Store page approved and public for at least two weeks before release.
- Build submitted for Valve review.
- Achievements, cloud saves, controller support, and Steam Deck behaviour verified.
- Crash, save-corruption, and clean-install tests passed.
- Support and patch plan ready.

Gate: Release only when the build is stable and the store page accurately represents the game.

### Milestone 6 — Launch and post-launch

Deliverables:

- Launch-day monitoring.
- Hotfix branch ready.
- Player feedback triage.
- Balance patch if needed.
- Post-launch content decision based on sales, reviews, and player requests.

---

## 11. Steam release requirements to plan for

The coding agent and Ho must verify current Steamworks rules during production. Known planning points:

- Steam Direct fee: **US$100 per product**, recoupable after US$1,000 adjusted gross revenue.
- Steamworks onboarding requires identity, bank, and tax information.
- There is a waiting period after paying the app fee before release.
- Store page must be approved and publicly visible as “Coming Soon” for at least two weeks before release.
- Store presence and game build require Valve review.
- Ho must personally handle account, tax, banking, and payment steps.
- Store assets, trailer, screenshots, descriptions, system requirements, age/content questionnaires, and AI-content disclosure must be accurate.
- Achievements, cloud saves, controller support, and Steam Deck compatibility claims on the store page must match the shipped build.

Marketing should begin before the game is finished:

- Steam page as soon as the vertical slice looks representative.
- Short gameplay clips showing co-op, throws, weapons, food, bosses, and 1990s anime-style locations.
- Demo for Steam Next Fest if quality is high enough.
- Retro-gaming, beat-'em-up, and 1990s anime communities, without spamming.
- Press/streamer outreach focused on co-op and local identity.
- Wishlist goal and launch-date decision based on demo feedback.

---

## 12. Budget and planning estimates

The coding agent should provide estimate ranges for:

- Technical spike.
- Engine/Steamworks integration.
- Gameplay scripting.
- Level implementation.
- UI/menus.
- Build and packaging automation.
- QA and bug fixing.
- Localisation implementation.
- Post-launch support.

Separate estimates are needed from artists/audio contributors for:

- Character design.
- Sprite animation.
- Backgrounds.
- Effects.
- Portraits and key art.
- Music.
- Sound effects.
- Voice recording.
- Trailer editing.
- Steam capsule art.

Planning warning:

- A six-stage polished beat-'em-up is not a weekend project.
- Ho does not want hard deadlines or rushed work. Estimates exist to choose scope wisely and avoid burnout, not to force crunch.
- Do not treat any generic month range as a commitment. It is only a placeholder until measured throughput exists.
- Re-estimate after v0.1 using observed build/scripting speed, and again after the vertical slice using measured frame production, background production, implementation time, balancing time, playtest iteration count, and defect-fix rate.
- The estimate must show assumptions: team size, available hours, finished frames per day, stages/enemies/bosses included, revision allowance, QA allowance, and contingency.
- If quality requires more time, prefer taking time or reducing scope over shipping rough work.

---

## 13. Testing plan

### 13.1 Technical tests

- Clean Windows install through Steam.
- Clean Linux/Steam Deck install through Steam.
- Launch with and without Steam running.
- Controller hot-plug and disconnect.
- Two controllers plus keyboard combinations.
- Fullscreen, borderless, windowed, resolution changes, alt-tab.
- Steam overlay.
- Achievements unlock once and persist.
- Cloud save upload/download and conflict behaviour.
- Save corruption recovery.
- Long session stability.
- Performance on low-end integrated graphics.
- No missing DLLs or dependency errors.
- Uninstall/reinstall behaviour.

### 13.2 Gameplay tests

- First-time player onboarding.
- Solo difficulty.
- Co-op difficulty and revive behaviour.
- Enemy combination fairness.
- Boss fairness.
- Weapon balance.
- Food/healing economy.
- Special-meter economy.
- Score/rank attainability.
- Stage length and pacing.
- Character balance.
- Speedrun and score-attack exploits.
- Soft-locks, enemy stuck states, camera locks, and progression triggers.

### 13.3 Playtest metrics

Collect qualitative and quantitative feedback:

- Time to first successful combo.
- Deaths per stage.
- Continues used.
- Stage completion time.
- Damage taken by enemy type.
- Most-used and least-used moves.
- Whether players use throws, weapons, dodge, and specials.
- Fun rating after 5, 15, and 30 minutes.
- Desire to replay.
- Wishlist intent at proposed price.

Do not add invasive analytics or collect personal data without a clear privacy policy and player consent where required.

---

## 14. Major risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| OpenBOR Steam packaging is awkward | Launch delay or unpolished product | Technical spike before content production |
| Steamworks integration requires deep engine changes | Extra cost and maintenance | Prototype achievements/cloud/input early |
| Art production is too slow | Game looks rough or scope collapses | Vertical slice, frame budget, reusable rigs, hire/contract artist |
| Combat feels floaty or unfair | Players refund and do not replay | Playtest early, tune hit-stop, telegraphs, enemy aggression |
| Scope creep | Never ships | Six-stage launch cap, stretch goals separated |
| Copyrighted assets slip in | Steam removal/legal risk | Asset register, no fan-module assets, licence review |
| Online co-op expectation | Negative reviews | Exclude native online co-op from launch plan; market local co-op clearly; test Remote Play Together only as optional feature |
| Controller/display bugs | Refunds and bad reviews | Test matrix from spike onward |
| 1990s anime style becomes a direct copy or generic nostalgia | Legal risk and weak identity | Original characters/city/story, clear art bible, avoid copying poses, costumes, names, stages, and music |
| AI-generated assets look inconsistent | Rough presentation and disclosure issues | Human-led final art, provenance records, Steam disclosure check |
| Team burnout | Abandoned project | Milestone gates, manageable scope, regular playable builds |
| Estimate based on hope rather than measured throughput | Schedule/budget collapse | Re-estimate after v0.1 and vertical slice using measured art/scripting speed |
| Missing licence/provenance in shipped asset | Steam removal/legal risk | Build-blocking asset-validation and pre-release compliance checklist |

---

## 15. Decisions Ho needs to make

The coding agent should ask or recommend defaults for:

1. Is local two-player co-op sufficient for launch, with online co-op excluded?
2. Is Windows + Steam Deck/Linux enough, or is macOS required?
3. What is the maximum budget for art, audio, and development?
4. Will Ho hire/contract a sprite artist, or must the art style adapt to available resources?
5. Which 1990s anime/arcade references define the vibe, and which elements must be avoided to prevent direct copying?
6. Should the tone be heroic arcade action, gritty street crime, or a mixture?
7. Target price: US$14.99, US$19.99, or another point?
8. Preferred working pace and quality trade-offs, given Ho does not want hard deadlines?
9. Is a public demo/Steam Next Fest part of the plan?
10. Which Steam features are mandatory at launch?

Recommended defaults if Ho does not specify:

- Local two-player co-op only.
- Windows first, Steam Deck/Linux second, macOS optional.
- Original 1990s anime/arcade setting in a fictional American city.
- US$16.99–US$19.99 launch price.
- Achievements, cloud saves, full controller support, and Steam Deck support are mandatory.
- Four-player co-op, native online co-op, and Workshop are out of scope for launch; Remote Play Together is optional testing only.

---

## 16. Specific review questions for the coding agent

Please answer these in the review report. Also state the development machine OS/architecture, exact v0.1 build/run commands, and whether Ho successfully played the baseline.

1. Is OpenBOR the right engine for this Steam product? Why or why not?
2. Which exact OpenBOR commit/tag should be pinned for the spike?
3. Can the game launch directly without showing an OpenBOR module-selection menu?
4. Where will saves, settings, logs, and screenshots be stored on Windows and Linux?
5. How should Steamworks be integrated with the least invasive engine changes?
6. Can OpenBOR scripts trigger achievements and stats cleanly?
7. How will Steam Input, controller remapping, hot-plugging, and glyphs work?
8. What display resolutions and scaling modes are supported reliably?
9. What is the cleanest repository and build structure?
10. How will Windows and Linux builds be automated?
11. What dependencies and licences must ship with the game?
12. What parts of the proposed combat/mode scope are easy, hard, or impossible in OpenBOR?
13. Confirm four-player co-op, native online co-op, and Workshop are excluded from launch scope. What evidence would justify reopening any of them later?
14. Can Remote Play Together work acceptably, and what must not be claimed on the store page?
15. What tooling is needed for character, level, animation, and script iteration?
16. What are the top ten technical risks?
17. What should be cut first if budget, art throughput, or quality risk requires scope reduction?
18. What would make Godot a better choice despite OpenBOR's genre-specific advantages?
19. What is the estimated effort for spike, vertical slice, alpha, beta, and release candidate?
20. What acceptance tests must pass before full production begins?

---

## 17. Expected coding-agent review deliverable

The coding agent should deliver the playable v0.1 baseline and return a Markdown report containing:

1. **Verdict:** proceed with OpenBOR / proceed with conditions / pivot to Godot / stop.
2. **Evidence:** repository findings, build results, documentation references, and any prototype tests performed.
3. **Architecture recommendation:** repository layout, engine fork strategy, Steamworks integration design.
4. **Spike plan:** tasks, order, estimate, and acceptance criteria.
5. **Production estimate:** effort ranges by milestone.
6. **Risk register:** likelihood, impact, mitigation, and owner.
7. **Scope cuts:** what to remove first, second, and third if needed.
8. **Open questions:** decisions only Ho can make.
9. **Playable baseline evidence:** build/run commands, controls, screenshot or capture, known issues, and confirmation that the game was played on the development machine.
10. **Next action:** the single smallest step that reduces the biggest uncertainty.

The review should be honest about unknowns. Do not claim Steam readiness, controller support, cloud saves, or packaging quality until tested.

---

## 18. Definition of success

The project is successful if:

- Ho himself enjoys playing it and wants another run.
- A first-time player is having fun within one minute.
- Solo play is satisfying and co-op is better.
- The 1990s anime/arcade presentation is memorable, stylish, and clearly original.
- Players finish a roughly 45-60 minute first clear and immediately consider another run with a different character, difficulty, or friend.
- The Steam build launches cleanly, supports controllers and Steam Deck, saves reliably, and does not feel like a fan module wrapped in an engine menu.
- Reviews praise combat feel, art, co-op, and value for money.
- The game earns back the Steam Direct fee and, ideally, funds further content or the next game.

The project should be stopped or radically rescoped if:

- The vertical slice is not fun after focused combat/art iteration.
- Art production cannot reach a consistent commercial standard within budget.
- Steam packaging or controller support requires disproportionate engine work.
- The team cannot sustain the craft and iteration required for six polished stages without rushing or burnout.
- The only way to finish is to use unlicensed assets.

---

## 19. References

- OpenBOR GitHub repository: https://github.com/DCurrent/openbor
- OpenBOR compiling guide: https://raw.githubusercontent.com/DCurrent/openbor/master/COMPILING.md
- OpenBOR licence: https://raw.githubusercontent.com/DCurrent/openbor/master/LICENSE
- ChronoCrash/OpenBOR wiki: https://chronocrash.com/openbor/wiki/index.php?title=Main_Page
- Steam Direct: https://partner.steamgames.com/steamdirect
- Steam release process: https://partner.steamgames.com/doc/store/releasing

Note: Steamworks and OpenBOR details change over time. Verify current documentation and repository state before implementation or public claims.
