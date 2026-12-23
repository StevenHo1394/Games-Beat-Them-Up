from __future__ import annotations

import re
import struct
import sys
from pathlib import Path


KEYBOARD_DEFAULTS = {
    "CONTROL_DEFAULT1_UP": "SDL_SCANCODE_W",
    "CONTROL_DEFAULT1_DOWN": "SDL_SCANCODE_S",
    "CONTROL_DEFAULT1_LEFT": "SDL_SCANCODE_A",
    "CONTROL_DEFAULT1_RIGHT": "SDL_SCANCODE_D",
    "CONTROL_DEFAULT1_FIRE1": "SDL_SCANCODE_P",
    "CONTROL_DEFAULT1_FIRE2": "SDL_SCANCODE_UNKNOWN",
    "CONTROL_DEFAULT1_FIRE5": "SDL_SCANCODE_J",
}

SAVED_DEFAULT_KEYS = (26, 22, 4, 7, 19, 0, 29, 27, 13)
SAVED_LEGACY_DEFAULT_KEYS = (
    (82, 81, 80, 79, 4, 22, 29, 27, 7),
    (81, 82, 80, 79, 4, 22, 29, 27, 7),
    (26, 22, 4, 7, 19, 14, 29, 27, 13),
)


def patch_keyboard_defaults(source: Path) -> None:
    header = source / "engine" / "sdl" / "control.h"
    with header.open("r", encoding="utf-8", newline="") as input_file:
        text = input_file.read()
    original = text

    for name, value in KEYBOARD_DEFAULTS.items():
        pattern = re.compile(rf"(?m)^(#define\s+{name}\s+)SDL_SCANCODE_[A-Z0-9_]+(\s*)$")
        if len(pattern.findall(text)) != 1:
            raise RuntimeError(f"Expected one default definition for {name} in {header}")
        text = pattern.sub(rf"\g<1>{value}\g<2>", text)

    if text != original:
        with header.open("w", encoding="utf-8", newline="") as output_file:
            output_file.write(text)


def patch_saved_keyboard_mapping(settings: Path) -> None:
    if not settings.exists():
        return

    data = bytearray(settings.read_bytes())
    keymap_offset = 40
    key_count = len(SAVED_DEFAULT_KEYS)
    if len(data) < keymap_offset + key_count * 4:
        raise RuntimeError(f"OpenBOR settings file is truncated: {settings}")

    current_keys = struct.unpack_from(f"<{key_count}i", data, keymap_offset)
    if current_keys in SAVED_LEGACY_DEFAULT_KEYS:
        struct.pack_into(f"<{key_count}i", data, keymap_offset, *SAVED_DEFAULT_KEYS)
        settings.write_bytes(data)
    elif current_keys != SAVED_DEFAULT_KEYS:
        print(f"Preserving non-default keyboard mapping in {settings}")


def patch_openbor_pause_menu(source: Path) -> None:
    engine = source / "engine" / "openbor.c"
    with engine.open("r", encoding="utf-8", newline="") as input_file:
        text = input_file.read()
    original = text
    newline = "\r\n" if "\r\n" in text else "\n"

    global_anchor = "int                 endgame             = 0;"
    if "int                 restart_current_level = 0;" not in text:
        if text.count(global_anchor) != 1:
            raise RuntimeError(f"Expected one endgame declaration in {engine}")
        text = text.replace(
            global_anchor,
            global_anchor + newline + "int                 restart_current_level = 0;",
        )

    if "static char pause_options[][16] = {" not in text:
        pause_menu = """void pausemenu()
{
    static char pause_options[][16] = {
        "Resume",
        "Restart Stage",
        "Quit to Title",
        "Exit Game"
    };
    int pauselector = 0;
    int flash_tick = 0;
    int quit = 0;
    int exit_game = 0;
    int controlp = 0, i;
    key_mask_t newkeys;
    s_set_entry *set = levelsets + current_set;
    s_screen *pausebuffer = allocscreen(videomodes.hRes, videomodes.vRes, PIXEL_32);

    copyscreen(pausebuffer, vscreen);
    spriteq_draw(pausebuffer, 0, MIN_INT, MAX_INT, 0, 0);
    spriteq_clear();
    spriteq_add_screen(0, 0, MIN_INT, pausebuffer, NULL, 0);
    spriteq_lock();

    for(i = 0; i < set->maxplayers; i++)
    {
        if(player[i].ent && (player[i].newkeys & (FLAG_START | FLAG_ESC)))
        {
            controlp = i;
            break;
        }
    }

    _pause = 2;
    bothnewkeys = 0;
    while(!quit)
    {
        _menutextmshift(0, -3, 0, 0, 0, Tr("Pause"));
        for(i = 0; i < 4; i++)
        {
            const char *label = Tr(pause_options[i]);
            int width = font_string_width(0, "%s", label);
            int x = (videomodes.hRes - width) / 2;
            int y = _liney(0, i - 1);
            font_printf(x, y, 0, 0, "%s", label);

            if(i == pauselector && (flash_tick / 15) % 2 == 0)
            {
                int left = x - 5;
                int top = y - 3;
                int right = x + width + 4;
                int bottom = y + fontheight(0) + 2;
                int layer = HUD_Z + 3;
                spriteq_add_line(left, top, right, top, layer, color_yellow, NULL);
                spriteq_add_line(right, top, right, bottom, layer, color_yellow, NULL);
                spriteq_add_line(right, bottom, left, bottom, layer, color_yellow, NULL);
                spriteq_add_line(left, bottom, left, top, layer, color_yellow, NULL);
            }
        }

        update(1, 0);
        newkeys = player[controlp].newkeys;

        if(newkeys & FLAG_MOVEUP)
        {
            pauselector = (pauselector + 3) % 4;
            sound_play_sample(global_sample_list.beep, 0, savedata.effectvol, savedata.effectvol, 100);
        }
        else if(newkeys & FLAG_MOVEDOWN)
        {
            pauselector = (pauselector + 1) % 4;
            sound_play_sample(global_sample_list.beep, 0, savedata.effectvol, savedata.effectvol, 100);
        }

        if(newkeys & (FLAG_START | FLAG_ATTACK))
        {
            if(pauselector == 1)
            {
                restart_current_level = 1;
                endgame = 1;
            }
            else if(pauselector == 2)
            {
                goto_mainmenu(3);
            }
            else if(pauselector == 3)
            {
                exit_game = 1;
            }
            quit = 1;
            sound_pause_music(0);
            sound_pause_sample(0);
            sound_play_sample(global_sample_list.beep_2, 0, savedata.effectvol, savedata.effectvol, 100);
            pauselector = 0;
        }
        if(newkeys & FLAG_ESC)
        {
            quit = 1;
            sound_pause_music(0);
            sound_pause_sample(0);
            sound_play_sample(global_sample_list.beep_2, 0, savedata.effectvol, savedata.effectvol, 100);
            pauselector = 0;
        }
        if(newkeys & FLAG_SCREENSHOT)
        {
            _pause = 1;
            sound_pause_music(1);
            sound_pause_sample(1);
            sound_play_sample(global_sample_list.beep_2, 0, savedata.effectvol, savedata.effectvol, 100);
            menu_options();
        }
        flash_tick++;
    }
    _pause = 0;
    bothnewkeys = 0;
    spriteq_unlock();
    spriteq_clear();
    freescreen(&pausebuffer);

    if(exit_game)
    {
        borShutdown(0, DEFAULT_SHUTDOWN_MESSAGE);
    }
}"""
        pause_menu = pause_menu.replace("\n", newline)
        pattern = re.compile(
            r"void pausemenu\(\)\r?\n\{.*?\r?\n\}\r?\n(?=\r?\nunsigned getFPS\(void\))",
            re.DOTALL,
        )
        text, replacements = pattern.subn(lambda _match: pause_menu + newline, text)
        if replacements != 1:
            raise RuntimeError(f"Expected one pausemenu function in {engine}")

    old_quit_to_title = (
        "else if(pauselector == 2)"
        + newline
        + "            {"
        + newline
        + "                goto_mainmenu(1);"
    )
    new_quit_to_title = old_quit_to_title.replace("goto_mainmenu(1);", "goto_mainmenu(3);")
    if old_quit_to_title in text:
        text = text.replace(old_quit_to_title, new_quit_to_title, 1)

    pause_trigger = "if (player[i].ent && (player[i].newkeys & FLAG_START))"
    if "if (player[i].ent && (player[i].newkeys & (FLAG_START | FLAG_ESC)))" not in text:
        if text.count(pause_trigger) != 1:
            raise RuntimeError(f"Expected one gameplay pause trigger in {engine}")
        text = text.replace(
            pause_trigger,
            "if (player[i].ent && (player[i].newkeys & (FLAG_START | FLAG_ESC)))",
        )

    playlevel_failure = "else if(!playlevel(le->filename))"
    if "else if(!playlevel(le->filename) && !restart_current_level)" not in text:
        if text.count(playlevel_failure) != 1:
            raise RuntimeError(f"Expected one playlevel result check in {engine}")
        text = text.replace(
            playlevel_failure,
            "else if(!playlevel(le->filename) && !restart_current_level)",
        )

    level_advance = "            if(le->gonext == 1)"
    restart_check = """            if(restart_current_level)
            {
                restart_current_level = 0;
                continue;
            }
            if(le->gonext == 1)"""
    restart_check = restart_check.replace("\n", newline)
    if restart_check not in text:
        if text.count(level_advance) != 1:
            raise RuntimeError(f"Expected one level advance block in {engine}")
        text = text.replace(level_advance, restart_check)

    if text != original:
        with engine.open("w", encoding="utf-8", newline="") as output_file:
            output_file.write(text)


def patch_menu_text_macro(source: Path) -> None:
    header = source / "engine" / "openbor.h"
    with header.open("r", encoding="utf-8", newline="") as input_file:
        text = input_file.read()
    original = text
    newline = "\r\n" if "\r\n" in text else "\n"
    original_pattern = re.compile(
        r"(?m)^#define _menutextm\(font, line, shift, string, args\.\.\.\)[^\r\n]*$"
    )
    patched_pattern = re.compile(
        r"(?ms)^#define _menutextm\(selected, line, shift, string, args\.\.\.\)[^\r\n]*\r?\n"
        r"    do \{ \\\r?\n.*?^    \} while \(0\)$"
    )

    if original_pattern.search(text) or patched_pattern.search(text):
        macro = r"""#define _menutextm(selected, line, shift, string, args...) \
    do { \
        int _menu_text_setting = (selected); \
        int _menu_text_selected = (_menu_text_setting == 1); \
        int _menu_text_font = (_menu_text_setting == 0 || _menu_text_selected) ? 0 : _menu_text_setting; \
        int _menu_text_width = font_string_width(_menu_text_font, string, ##args); \
        int _menu_text_x = (videomodes.hRes - _menu_text_width) / 2 + \
            (int)((shift) * (fontmonowidth(_menu_text_font) + 1)); \
        int _menu_text_y = _liney(_menu_text_font, line); \
        font_printf(_menu_text_x, _menu_text_y, _menu_text_font, 0, string, ##args); \
        if (_menu_text_selected && ((timer_uticks() / 300000) % 2 == 0)) { \
            int _menu_left = _menu_text_x - 5; \
            int _menu_top = _menu_text_y - 3; \
            int _menu_right = _menu_text_x + _menu_text_width + 4; \
            int _menu_bottom = _menu_text_y + fontheight(_menu_text_font) + 2; \
            int _menu_layer = HUD_Z + 3; \
            spriteq_add_line(_menu_left, _menu_top, _menu_right, _menu_top, _menu_layer, color_yellow, NULL); \
            spriteq_add_line(_menu_right, _menu_top, _menu_right, _menu_bottom, _menu_layer, color_yellow, NULL); \
            spriteq_add_line(_menu_right, _menu_bottom, _menu_left, _menu_bottom, _menu_layer, color_yellow, NULL); \
            spriteq_add_line(_menu_left, _menu_bottom, _menu_left, _menu_top, _menu_layer, color_yellow, NULL); \
        } \
    } while (0)"""
        macro = macro.replace("\n", newline)
        if original_pattern.search(text):
            text, replacements = original_pattern.subn(lambda _match: macro, text)
        else:
            text, replacements = patched_pattern.subn(lambda _match: macro, text)
        if replacements != 1:
            raise RuntimeError(f"Expected one _menutextm macro in {header}")
    elif "#define _menutextm(selected, line, shift, string, args...)" not in text:
        raise RuntimeError(f"Could not find the _menutextm macro in {header}")

    if text != original:
        with header.open("w", encoding="utf-8", newline="") as output_file:
            output_file.write(text)


def patch_entity_sprite_bounds(source: Path) -> None:
    engine = source / "engine" / "openbor.c"
    with engine.open("r", encoding="utf-8", newline="") as input_file:
        text = input_file.read()
    original = text
    newline = "\r\n" if "\r\n" in text else "\n"

    entity_frame = re.compile(r"(?m)^(\s*)if\(f < sprites_loaded\)$")
    guarded_entity_frame = re.compile(r"(?m)^\s*if\(f >= 0 && f < sprites_loaded\)$")
    if entity_frame.search(text):
        text, replacements = entity_frame.subn(r"\1if(f >= 0 && f < sprites_loaded)", text)
        if replacements != 1:
            raise RuntimeError(f"Expected one entity sprite bounds check in {engine}")
    elif not guarded_entity_frame.search(text):
        raise RuntimeError(f"Could not find the entity sprite bounds check in {engine}")

    shadow_frame = re.compile(
        r"(?m)^(\s*if \(e->shadow_config_flags & "
        r"\(SHADOW_CONFIG_GRAPHIC_REPLICA_AIR \| SHADOW_CONFIG_GRAPHIC_REPLICA_GROUND\) && )"
        r"f < sprites_loaded(\) //gfx shadow)$"
    )
    guarded_shadow_frame = re.compile(
        r"(?m)^\s*if \(e->shadow_config_flags & "
        r"\(SHADOW_CONFIG_GRAPHIC_REPLICA_AIR \| SHADOW_CONFIG_GRAPHIC_REPLICA_GROUND\) && "
        r"f >= 0 && f < sprites_loaded\) //gfx shadow$"
    )
    if shadow_frame.search(text):
        text, replacements = shadow_frame.subn(r"\1f >= 0 && f < sprites_loaded\2", text)
        if replacements != 1:
            raise RuntimeError(f"Expected one entity shadow bounds check in {engine}")
    elif not guarded_shadow_frame.search(text):
        raise RuntimeError(f"Could not find the entity shadow bounds check in {engine}")

    plain_shadow_add = """                                spriteq_add_sprite(qx, qy, z, shadowsprites[useshadow - 1], &shadowmethod, 0);
                                if (use_mirror)
                                {
                                    spriteq_add_sprite(qx, sy, sz, shadowsprites[useshadow - 1], &shadowmethod, 0);
                                }""".replace("\n", newline)
    guarded_plain_shadow_add = """                                if (useshadow > 0 && useshadow <= (int)(sizeof(shadowsprites) / sizeof(shadowsprites[0])) &&
                                        shadowsprites[useshadow - 1] >= 0 &&
                                        (uint64_t)shadowsprites[useshadow - 1] < sprites_loaded)
                                {
                                    spriteq_add_sprite(qx, qy, z, shadowsprites[useshadow - 1], &shadowmethod, 0);
                                    if (use_mirror)
                                    {
                                        spriteq_add_sprite(qx, sy, sz, shadowsprites[useshadow - 1], &shadowmethod, 0);
                                    }
                                }""".replace("\n", newline)
    if guarded_plain_shadow_add in text:
        pass
    elif text.count(plain_shadow_add) == 1:
        text = text.replace(plain_shadow_add, guarded_plain_shadow_add)
    else:
        raise RuntimeError(f"Expected one plain shadow sprite block in {engine}")

    if text != original:
        with engine.open("w", encoding="utf-8", newline="") as output_file:
            output_file.write(text)


def patch_sprite_queue_lookup(source: Path) -> None:
    sprite_queue = source / "engine" / "source" / "gamelib" / "spriteq.c"
    with sprite_queue.open("r", encoding="utf-8", newline="") as input_file:
        text = input_file.read()
    original = text

    newline = "\r\n" if "\r\n" in text else "\n"
    old_lookup = """    extern s_sprite_map *sprite_map;
    s_sprite *loadsprite2(char * filename, int * width, int * height);
    s_sprite *frame = sprite_map[id].node->sprite;
    if(frame == NULL)
    {
        sprite_map[id].node->sprite = frame = loadsprite2(sprite_map[id].node->filename, NULL, NULL);
    }""".replace("\n", newline)
    guarded_lookup = """    extern s_sprite_map *sprite_map;
    extern uint64_t sprites_loaded;
    s_sprite *loadsprite2(char * filename, int * width, int * height);
    s_sprite_map *entry;
    s_sprite *frame;

    if(sprite_map == NULL || id < 0 || (uint64_t)id >= sprites_loaded)
    {
        printf("spriteq_add_sprite: invalid sprite id %d (loaded=%" PRIu64 ")\\n", id, sprites_loaded);
        return;
    }

    entry = &sprite_map[id];
    if(entry->node == NULL)
    {
        printf("spriteq_add_sprite: sprite id %d has no map node\\n", id);
        return;
    }

    frame = entry->node->sprite;
    if(frame == NULL)
    {
        frame = loadsprite2(entry->node->filename, NULL, NULL);
        if(frame == NULL)
        {
            printf("spriteq_add_sprite: failed to load sprite id %d from %s\\n", id, entry->node->filename);
            return;
        }
        entry->node->sprite = frame;
    }""".replace("\n", newline)

    if guarded_lookup in text:
        pass
    elif text.count(old_lookup) == 1:
        text = text.replace(old_lookup, guarded_lookup)
    else:
        raise RuntimeError(f"Expected one sprite lookup block in {sprite_queue}")

    if text != original:
        with sprite_queue.open("w", encoding="utf-8", newline="") as output_file:
            output_file.write(text)


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: patch_openbor_controls.py OPENBOR_SOURCE SETTINGS_FILE")

    source = Path(sys.argv[1])
    patched_files = (
        source / "engine" / "sdl" / "control.h",
        source / "engine" / "openbor.h",
        source / "engine" / "openbor.c",
        source / "engine" / "source" / "gamelib" / "spriteq.c",
    )
    before = {path: path.read_bytes() for path in patched_files}

    patch_keyboard_defaults(source)
    patch_menu_text_macro(source)
    patch_openbor_pause_menu(source)
    patch_entity_sprite_bounds(source)
    patch_sprite_queue_lookup(source)
    patch_saved_keyboard_mapping(Path(sys.argv[2]))

    changed = [path for path in patched_files if path.read_bytes() != before[path]]
    if changed:
        print("Patched OpenBOR files:")
        for path in changed:
            print(f"  {path.relative_to(source)}")
    else:
        print("OpenBOR source already patched; no engine files changed.")


if __name__ == "__main__":
    main()
