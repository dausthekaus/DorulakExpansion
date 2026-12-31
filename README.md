# Dorulak Expansion

[Download the latest release](https://github.com/dausthekaus/DorulakExpansion/releases/latest) and extract **DorulakExpansion.zip** into Kenshi’s mods directory. The resulting path should be `mods/DorulakExpansion/DorulakExpansion.mod`.

![Raider Power Armor on the male rig](art/Review/Raider_Male-Ogre.png)

Enable **PowerArmorFramework**, **Dorulak**, then **DorulakExpansion** in Meitou. Save any open level edits before restarting. The add-on contains native FCS records, sixteen rigged armor meshes, custom buildings and furniture, a workshop layout, textures, inventory icons and a PAF registry for both suits. It uses the original mods' equipment by reference and needs no additional runtime extension.

## Scrap Raiders

Hostile scavengers travel alone or in pairs. Every raider wears the loot-only Raider suit and carries one loose PAF module. The cuirass has a 3×3 grid, 2 energy and +5% strength. The greaves supply 1 more energy. The suit weighs 36 kg and has reduced coverage and protection compared with Recovered armor. The cuirass alone applies ×0.70 Athletics, ×0.50 Stealth, ×0.50 Assassination and ×0.88 Dodge.

The patrol has one share of the base roaming weights in the Deadlands (1/105), Shem (1/109) and Grey Desert (1/94). The Border Zone is excluded and marked as a no-go zone. Existing Deadlands and Shem weights are multiplied uniformly to keep these encounters rare with integer weights. Other mods editing those same entries may affect the ratios. Availability and local population limits affect actual encounters.

## Try the Recovered suit

Choose **Recovered Power Armor - Field Test** under New Game. A lone salvager starts at The Hub with the cuirass, greaves, boots, helmet, a DHK-1 katana and 1,000 cats. The katana has equal chances of rolling Mk II or Mk III on a new start. Existing items and Dorulak’s own starts are unchanged.

* **Crafting** — Research Power Armor Workbench first. In level 5 Smithing, research **Recovered Power Armor** with one Ancient Science Book. All four pieces are made at the Power Armor Workbench.
* **Modules** — Open Inventory → Modules with the cuirass equipped. Its 4×4 grid starts with 2 energy. The helmet, greaves and boots each contribute 1 for a total of 5. The initial tuning gives +10% strength, +2 combat defence on the cuirass and 21 kg total base weight.
* **Shopping** — Both specialists can stock all four pieces and all 16 modules. At the Labs, each armor piece has four times the selection weight of a module. At the Station they have equal weight. The shops refresh every 24 hours. Any individual restock can have duplicates or missing pieces.

Ten existing Tech Hunter equipment shop templates gain a share of modules while keeping their usual stock budgets and restock intervals. Try Travel and Repairs in World's End or Flats Lagoon, or Tech Hunter Shop in Black Scratch or Mourn. These shops receive no Recovered armor. The Great Library, bars and shared-faction shops keep their normal stock.

## DHN Control Tower, Stationhouse and Field Post

Save open editor work and restart Meitou. Research **Heavy Building Foundations** in Core, level 3. It unlocks five build-menu entries.

| Category | Building | Construction |
| --- | --- | --- |
| BUILDINGS | DHN Control Tower | 24 building materials and 8 iron plates |
| BUILDINGS | DHN Stationhouse | 30 building materials and 10 iron plates |
| BUILDINGS | DHN Field Post | 5 building materials |
| STORAGE | DHN Tool Locker | 2 iron plates |
| INTERIOR | DHN Service Table | 1 iron plate |

All three buildings stand on deep stone bases. The Control Tower and Stationhouse each allow 62 units of vertical adjustment and the Field Post allows 48, up from 20. Face the ramp toward accessible terrain. Check that its lower end meets the ground and that the high side of the slope stays below the door. The windows are opaque. All three use Kenshi's existing Small Shack sliding door. No building changes an existing town or places a new one.

**Control Tower** has a covered porch, a 120-degree spiral staircase along the east wall and an open passage to the balcony upstairs. Face the entrance toward the area you want to overlook. The station uses the DHN Watch Room layout. The roof and antenna are decorative. [Exterior](art/Review/DHN_Control_Tower.png) · [Upper floor](art/Review/DHN_Tower_Upper.png). Rebuild with Blender using `art/tower.py`, then run `python3 art/collisions.py` and `./build.sh`.

**Player construction** gives you an empty shell. Unlock **Power Armor Workbench** through PAF and build it under Crafting. Place the bench against the far wall of the lower room, with the worker side facing the aisle. Leave the right-hand stair and both landings clear. The included [ground floor](art/Review/DHN_Workshop.png) and [loft](art/Review/DHN_Loft.png) show one way to arrange the room. The ceiling lights are hidden in these previews.

**Town and editor use** has a native layout named **DHN Workshop** for the DHN Stationhouse. In FCS, set a resident squad's preferred building to DHN Stationhouse and its layout interior to DHN Workshop. Use an empty exterior layout. The layout places 39 objects, including three PAF workbenches, five storage units under the stairs, five shelves, four tables, seven lockers, six stools, three beds and six lights. Stock and furniture use the original records by reference. The smaller Field Post retains the Small Shack's layout choices.

Protect any later editor work when updating from the ZIP. The release includes both town placements. The Zeta update changes `DorulakExpansion.mod` and adds `Characters/Maria.bod2`. If you have since created new layouts in the same file, preserve and merge those first. Keep your current town and zone files.

### Building assets

Start with the [Blender locker exercise](ASSET_GUIDE.md). The editable buildings are [DHN Stationhouse](art/Source/DHN_Stationhouse.blend) and [DHN Field Post](art/Source/DHN_Post.blend). Save hand edits separately before regenerating the art. In the project directory, the following commands regenerate the meshes, box collisions, previews, example and mod records. The layout is authored in `art/workshop.json` and generated by `tools/Stationhouse.cs`.

```bash
export KENSHI_PATH="${KENSHI_PATH:-$HOME/.local/share/Steam/steamapps/common/Kenshi}"
python3 -B art/post_atlas.py
python3 -B art/collisions.py
bash art/run.sh post.py
bash art/run.sh station.py
bash art/run.sh locker_lesson.py
./build.sh
```

## Recovered Labs

The included map preserves the editor placement in zone 37.29. The town is at X 24188, Z −10318. Save any open editor work before restarting. Use a fresh world to check residents if the site was already populated in an older save. The game furnishes these buildings through native resident templates.

| Saved building | Role | Interior and residents |
| --- | --- | --- |
| Storm House 1 | Recovery Workshop | Mechanical Shop with an armor sign, a quartermaster and two guards |
| Watchtower 2 | Tech Hunter Barracks | Nine patrolling Tech Hunter guards, ten beds and four training dummies |
| Small Shack 14 beside the Storm House | Robotics Workshop | Skeleton Doctor, robotic limbs, repair kits, a robotics bench and a public skeleton repair bed (500 cats base fee, 2,000 cats with the Meitou skeleton bed multiplier) |
| Small Shack 15, farthest east | Power Station | Five small generators and a battery bank |
| Small Shack 16, beside the power station | Battery Station | Six battery banks |
| Outpost s-III 31 | Spare Parts Bar | Open around the clock with a bartender, a guard, Tech Hunter drifters and upstairs beds for 200 cats. Serves food and drinks and sells medical and travel supplies. |

Town resident priority and the order of the saved buildings determine the three shack assignments. Moving a shack while keeping its instance preserves that order. Replacing a shack or adding a new one can change which one gets the workshop. The gate, defenses, wind generators and campsite keep their editor placements.

## DHN Outpost Zeta

DHN Outpost Zeta is the former Dorulak Station in zone 50.29. Its placement and record ID are unchanged. The Dharian Expedition owns the outpost. Its default relations are neutral. It uses Tech Hunter trading and legal conventions, with no inherited alliances. Recovered Labs remains with the Tech Hunters. Keep its zone file and the current town list together with Recovered Labs in 37.29. Back up `leveldata/` before editing.

The eight station guards wear the four original Dorulak Infantry pieces. The seven other permanent residents wear DHN-Y Recon. Station-specific character records preserve weapons, armor grades and dialogue. Only Shek, Greenlanders and Scorchlanders roll for these jobs because the full sets require helmets and boots. Visiting drifters keep their regular gear. The Dorulak Armory in the Storm House also stocks the eight Infantry and DHN-Y pieces, the Recon and Logistics packs, the DHMC-2 crossbow and four Mk II or Mk III blades (C1 Katana, Longsword, DHB-1 and DHK-1). Stock rotates daily.

**Captain Maria** leads the tower watch. Look for a blonde Greenlander in DHN-Y armor at the Control Tower. Talk to her again to pick another topic. Her views on the Holy Nation, United Cities and Shek Kingdom do not change faction relations.

The town assigns furniture through resident templates when the area populates. If a save has already populated the site, check a fresh game before changing the buildings. The field posts are assigned by priority in placement order.

| Building | Interior | Residents |
|---|---|---|
| DHN Control Tower | DHN Watch Room | Captain Maria and two Dharian patrol guards |
| First DHN Field Post | Residential Small | Two gate guards |
| Second DHN Field Post | Residential Small | Two Dharian scouts |
| DHN Stationhouse | DHN Workshop | Two Dharian machinists and a workshop guard |
| Storm House | General Shop with Armor Sign | Dorulak Armory specialist and two guards |
| Outpost s-III | Bar with Bar Sign | Bartender, guard and visiting drifters |
| Small Shack | Power Station | Five generators and a battery bank, unstaffed |

For a new layout, set the squad’s **building** and **layout interior** in FCS. Use a layout associated with that building or one it shares interiors with. The building placement stays in the zone. The room’s local furniture positions live in `leveldata/interiors.level`. For this project edit `art/watch.json` or `art/workshop.json` and rebuild to preserve changes. Each row lists the building record ID, floor, local X, local Y and rotation in degrees. [Watch quarters](art/Review/DHN_Watch_Ground.png) · [Briefing room](art/Review/DHN_Watch_Upper.png)

The balcony trigger starts at height 70. Lowering it to deck level cuts off the porch in Meitou’s exterior navigation mesh. After changing collision, test the route from the road through the front door and up to the balcony. [Lower floor](art/Review/DHN_Tower_Ground.png) · [Upper floor](art/Review/DHN_Tower_Upper.png)

The offline `./build.sh --station /path/to/zone.X.Y.zone` and `--labs` helpers stage a single town from a clean, one-house Meitou editor export in `placement/leveldata/`. These are isolated test maps. Copying them over the live map would discard the existing town list.

## Rebuild and verify

Run `./build.sh` from the project directory with .NET 11, Meitou 0.59.2 and the dependencies installed. Set `KENSHI_PATH`, `BUILD_DOTNET_ROOT` or `MeitouDirectory` to override local paths. The tools validate each trade pool over 128 simulated fills, generate equipped characters, check the workbench and test both towns independently. The result is in `mod/DorulakExpansion/`. The build checks the saved town and discards its temporary test houses. For resident updates, install only the generated .mod file. Keep the live level files if you have made further edits and sync those edits back into the project before packaging.

PAF creates module records in its late data pass. Vanilla FCS cannot resolve every module link on its own. Rebuild from the source to restore the links if a manual save drops them. The add-on owns records 1–7 for shops and towns, 8–9 for material and research, 10–13 for armor, 14–16 for the test start, 17–21 for Recovered Labs residents, 22–26 for the Field Post and shared material, 27–38 for the Stationhouse and furniture, 39–46 for the Control Tower, 47–51 for station residents, 52–57 for their character records, 58 for the faction, 59 for the power station, 60 for the expedition weapon maker and 61–78 for Captain Maria, watch behavior and dialogue. Records 79–88 contain Raider equipment, the faction, raiders and patrol. The only research patch appends five buildings to Heavy Building Foundations.

### Art sources

Open the rigged files in `art/Source/`. The four `art/Review/*-Ogre.png` turnarounds show the exported meshes reimported into Blender on fitting bodies. The fitting bodies are excluded from the playable ZIP. Add `--raider` to the atlas, model, validation and review commands to regenerate the Raider suit. The modeling scripts use the adjacent Dorulak project's Kenshi rig, exporter and validation tools. Regenerating the models replaces the generated .blend files, so save hand edits separately.

```bash
cd art
python3 -B atlas.py
bash run.sh model.py --icons
bash run.sh model.py --male
bash run.sh validate.py
for sex in '' '--male'; do
    bash run.sh validate.py --poses $sex
    bash run.sh validate.py --poses $sex --broad
    bash run.sh review.py $sex
done
cd ..
./build.sh
```

Pose checks cover five poses from eight angles for standard and broad human fits. They allow exposed hands and the wrist seam. Extreme body sliders, other races, mixed sets and actual combat animations still need in-game checks.
