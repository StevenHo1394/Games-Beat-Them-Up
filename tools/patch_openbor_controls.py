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
    "CONTROL_DEFAULT1_FIRE2": "SDL_SCANCODE_K",
    "CONTROL_DEFAULT1_FIRE5": "SDL_SCANCODE_J",
}

SAVED_DEFAULT_KEYS = (26, 22, 4, 7, 19, 14, 29, 27, 13)
SAVED_LEGACY_DEFAULT_KEYS = (
    (82, 81, 80, 79, 4, 22, 29, 27, 7),
    (81, 82, 80, 79, 4, 22, 29, 27, 7),
    (26, 22, 4, 7, 19, 0, 29, 27, 13),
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


def patch_openbor_stage_complete(source: Path) -> None:
    engine = source / "engine" / "openbor.c"
    with engine.open("r", encoding="utf-8", newline="") as input_file:
        text = input_file.read()
    original = text
    newline = "\r\n" if "\r\n" in text else "\n"

    blur_anchor = "int                 restart_current_level = 0;"
    blur_helper = """int                 restart_current_level = 0;
static s_screen    *complete_blur_bg = NULL;

static void blur_dim_screen(s_screen *scr)
{
    int w = scr->width;
    int h = scr->height;
    u32 *dst = (u32 *)scr->data;
    u32 *src = (u32 *)malloc((size_t)w * (size_t)h * sizeof(u32));
    int x, y, dx, dy;
    if(!src)
    {
        return;
    }
    memcpy(src, dst, (size_t)w * (size_t)h * sizeof(u32));
    for(y = 0; y < h; y++)
    {
        for(x = 0; x < w; x++)
        {
            u32 sr = 0, sg = 0, sb = 0, count = 0;
            for(dy = -2; dy <= 2; dy++)
            {
                int sy = y + dy;
                if(sy < 0) sy = 0;
                if(sy >= h) sy = h - 1;
                for(dx = -2; dx <= 2; dx++)
                {
                    int sx = x + dx;
                    u32 px;
                    if(sx < 0) sx = 0;
                    if(sx >= w) sx = w - 1;
                    px = src[sy * w + sx];
                    sr += (px >> 16) & 0xFF;
                    sg += (px >> 8) & 0xFF;
                    sb += px & 0xFF;
                    count++;
                }
            }
            sr = (sr / count) * 55 / 100;
            sg = (sg / count) * 55 / 100;
            sb = (sb / count) * 55 / 100;
            dst[y * w + x] = 0xFF000000u | (sr << 16) | (sg << 8) | sb;
        }
    }
    free(src);
}""".replace("\n", newline)

    if "static void blur_dim_screen(" not in text:
        if text.count(blur_anchor) != 1:
            raise RuntimeError(f"Expected one restart_current_level declaration in {engine}")
        text = text.replace(blur_anchor, blur_helper)

    old_fade = """    if(!nofadeout)
    {
        fade_out(0, 0);
    }""".replace("\n", newline)
    new_fade = """    if(level_completed)
    {
        if(complete_blur_bg != NULL)
        {
            freescreen(&complete_blur_bg);
            complete_blur_bg = NULL;
        }
        complete_blur_bg = allocscreen(videomodes.hRes, videomodes.vRes, PIXEL_32);
        if(complete_blur_bg != NULL)
        {
            copyscreen(complete_blur_bg, vscreen);
            spriteq_draw(complete_blur_bg, 0, MIN_INT, MAX_INT, 0, 0);
            blur_dim_screen(complete_blur_bg);
        }
    }
    else if(!nofadeout)
    {
        fade_out(0, 0);
    }""".replace("\n", newline)

    if "blur_dim_screen(complete_blur_bg);" not in text:
        if text.count(old_fade) != 1:
            raise RuntimeError(f"Expected one level-end fade_out block in {engine}")
        text = text.replace(old_fade, new_fade)

    old_complete_bg = """    if(completebg)
    {
        // New alternative background path.""".replace("\n", newline)
    new_complete_bg = """    if(complete_blur_bg != NULL)
    {
        spriteq_clear();
        spriteq_add_screen(0, 0, MIN_INT, complete_blur_bg, NULL, 0);
        spriteq_lock();
    }
    else if(completebg)
    {
        // New alternative background path.""".replace("\n", newline)

    if "spriteq_add_screen(0, 0, MIN_INT, complete_blur_bg, NULL, 0);" not in text:
        if text.count(old_complete_bg) != 1:
            raise RuntimeError(f"Expected one completebg block in {engine}")
        text = text.replace(old_complete_bg, new_complete_bg)

    old_complete_draw = """        if(!scomplete[5])
        {
            font_printf(videomodes.hShift + scomplete[0], videomodes.vShift + scomplete[1], 3, 0, Tr("Stage %i Complete!"), num);
        }
        else
        {
            font_printf(videomodes.hShift + scomplete[0], videomodes.vShift + scomplete[1], 3, 0, Tr("Stage"));
            font_printf(videomodes.hShift + scomplete[2], videomodes.vShift + scomplete[3], 3, 0, "%i", num);
            font_printf(videomodes.hShift + scomplete[4], videomodes.vShift + scomplete[5], 3, 0, Tr("Complete"));
        }

        font_printf(videomodes.hShift + cbonus[0], videomodes.vShift + cbonus[1], 0, 0, Tr("Clear Bonus"));
        for(i = 0, j = 2, k = 3; i < levelsets[current_set].maxplayers; i++, j = j + 2, k = k + 2) if(player[i].lives > 0)
            {
                font_printf(videomodes.hShift + cbonus[j], videomodes.vShift + cbonus[k], 0, 0, (scoreformat ? "%09lu" : "%lu"), clearbonus[i]);
            }
        font_printf(videomodes.hShift + lbonus[0], videomodes.vShift + lbonus[1], 0, 0, Tr("Life bonus"));
        for(i = 0, j = 2, k = 3; i < levelsets[current_set].maxplayers; i++, j = j + 2, k = k + 2) if(player[i].lives > 0)
            {
                font_printf(videomodes.hShift + lbonus[j], videomodes.vShift + lbonus[k], 0, 0, (scoreformat ? "%09lu" : "%lu"), lifebonus[i]);
            }
        if(rush[0] >= 1 && showrushbonus == 1)
        {
            font_printf(videomodes.hShift + rbonus[0], videomodes.vShift + rbonus[1], 0, 0, Tr("Rush Bonus"));
            for(i = 0, j = 2, k = 3; i < levelsets[current_set].maxplayers; i++, j = j + 2, k = k + 2) if(player[i].lives > 0)
                {
                    font_printf(videomodes.hShift + rbonus[j], videomodes.vShift + rbonus[k], 0, 0, (scoreformat ? "%09lu" : "%lu"), rushbonus[i]);
                }
        }
        font_printf(videomodes.hShift + tscore[0], videomodes.vShift + tscore[1], 0, 0, Tr("Total Score"));
        for(i = 0, j = 2, k = 3; i < levelsets[current_set].maxplayers; i++, j = j + 2, k = k + 2) if(player[i].lives > 0)
            {
                font_printf(videomodes.hShift + tscore[j], videomodes.vShift + tscore[k], 0, 0, (scoreformat ? "%09" PRIu64 : "%" PRIu64), player[i].score);
            }""".replace("\n", newline)

    new_complete_draw = """        {
            char lines[5][128];
            int line_fonts[5];
            int line_count = 0;
            int row_h = fontheight(0) + 6;
            int title_h = fontheight(3) + 10;
            int total_h;
            int y;
            int active_p = 0;

            for(i = 0; i < levelsets[current_set].maxplayers; i++)
            {
                if(player[i].lives > 0)
                {
                    active_p = i;
                    break;
                }
            }

            (void)j;
            (void)k;
            snprintf(lines[line_count], sizeof(lines[line_count]), Tr("Stage %i Complete!"), num);
            line_fonts[line_count++] = 3;

            snprintf(lines[line_count], sizeof(lines[line_count]), scoreformat ? "%s: %09u" : "%s: %u", Tr("Clear Bonus"), (unsigned int)clearbonus[active_p]);
            line_fonts[line_count++] = 0;

            snprintf(lines[line_count], sizeof(lines[line_count]), scoreformat ? "%s: %09u" : "%s: %u", Tr("Life Bonus"), (unsigned int)lifebonus[active_p]);
            line_fonts[line_count++] = 0;

            if(rush[0] >= 1 && showrushbonus == 1)
            {
                snprintf(lines[line_count], sizeof(lines[line_count]), scoreformat ? "%s: %09u" : "%s: %u", Tr("Rush Bonus"), (unsigned int)rushbonus[active_p]);
                line_fonts[line_count++] = 0;
            }

            snprintf(lines[line_count], sizeof(lines[line_count]), scoreformat ? "%s: %09" PRIu64 : "%s: %" PRIu64, Tr("Total Score"), player[active_p].score);
            line_fonts[line_count++] = 0;

            total_h = title_h + (line_count - 1) * row_h;
            y = (videomodes.vRes - total_h) / 2;

            for(i = 0; i < line_count; i++)
            {
                int w = font_string_width(line_fonts[i], "%s", lines[i]);
                int x = (videomodes.hRes - w) / 2;
                font_printf(x, y, line_fonts[i], 0, "%s", lines[i]);
                y += (i == 0) ? title_h : row_h;
            }
        }""".replace("\n", newline)

    if "int total_h;" not in text:
        if text.count(old_complete_draw) != 1:
            raise RuntimeError(f"Expected one showcomplete draw block in {engine}")
        text = text.replace(old_complete_draw, new_complete_draw)

    old_complete_end = """    unload_background();

    screen_status &= ~IN_SCREEN_SHOW_COMPLETE;""".replace("\n", newline)
    new_complete_end = """    if(complete_blur_bg != NULL)
    {
        spriteq_unlock();
        spriteq_clear();
        freescreen(&complete_blur_bg);
        complete_blur_bg = NULL;
    }
    unload_background();

    screen_status &= ~IN_SCREEN_SHOW_COMPLETE;""".replace("\n", newline)

    if "freescreen(&complete_blur_bg);" not in text.split("void showcomplete(int num)")[1].split("void savelevelinfo()")[0]:
        if text.count(old_complete_end) != 1:
            raise RuntimeError(f"Expected one showcomplete end block in {engine}")
        text = text.replace(old_complete_end, new_complete_end)

    if text != original:
        with engine.open("w", encoding="utf-8", newline="") as output_file:
            output_file.write(text)


def patch_openbor_high_score_entry(source: Path) -> None:
    engine = source / "engine" / "openbor.c"
    with engine.open("r", encoding="utf-8", newline="") as input_file:
        text = input_file.read()
    original = text
    newline = "\r\n" if "\r\n" in text else "\n"

    # 1. Smooth visible score counting in showcomplete() with 0.5s input grace period.
    old_count_init = """    _time = 0;
    while(!done)""".replace("\n", newline)
    new_count_init = """    _time = 0;
    bothnewkeys = 0;
    while(!done)""".replace("\n", newline)

    if "bothnewkeys = 0;" not in text.split("void showcomplete(int num)")[1].split("void savelevelinfo()")[0]:
        sc_start = text.index("void showcomplete(int num)")
        sc_end = text.index("void savelevelinfo()", sc_start)
        sc_body = text[sc_start:sc_end]
        if sc_body.count(old_count_init) != 1:
            raise RuntimeError(f"Expected _time = 0 in showcomplete in {engine}")
        sc_body = sc_body.replace(old_count_init, new_count_init, 1)

        old_step = """                    if(clearbonus[i] > 0)
                    {
                        addscore(i, 10);
                        clearbonus[i] -= 10;
                        finishtime = 0;
                    }
                    else if(lifebonus[i] > 0)
                    {
                        addscore(i, 10);
                        lifebonus[i] -= 10;
                        finishtime = 0;
                    }
                    else if(rush[0] >= 1 && showrushbonus == 1 && (rushbonus[i] > 0))
                    {
                        addscore(i, 10);
                        rushbonus[i] -= 10;
                        finishtime = 0;
                    }""".replace("\n", newline)
        new_step = """                    u32 step;
                    if(clearbonus[i] > 0)
                    {
                        step = (clearbonus[i] >= 50) ? 50 : clearbonus[i];
                        addscore(i, step);
                        clearbonus[i] -= step;
                        finishtime = 0;
                    }
                    else if(lifebonus[i] > 0)
                    {
                        step = (lifebonus[i] >= 50) ? 50 : lifebonus[i];
                        addscore(i, step);
                        lifebonus[i] -= step;
                        finishtime = 0;
                    }
                    else if(rush[0] >= 1 && showrushbonus == 1 && (rushbonus[i] > 0))
                    {
                        step = (rushbonus[i] >= 50) ? 50 : rushbonus[i];
                        addscore(i, step);
                        rushbonus[i] -= step;
                        finishtime = 0;
                    }""".replace("\n", newline)
        if sc_body.count(old_step) != 1:
            raise RuntimeError(f"Expected one score counting step block in showcomplete in {engine}")
        sc_body = sc_body.replace(old_step, new_step, 1)

        old_skip = """        if(bothnewkeys & (FLAG_ANYBUTTON | FLAG_ESC))
        {
            done = 1;
        }""".replace("\n", newline)
        new_skip = """        if(_time > (u32)(global_config.game_speed / 2) && (bothnewkeys & (FLAG_ANYBUTTON | FLAG_ESC)))
        {
            done = 1;
        }""".replace("\n", newline)
        if sc_body.count(old_skip) != 1:
            raise RuntimeError(f"Expected one skip check in showcomplete in {engine}")
        sc_body = sc_body.replace(old_skip, new_skip, 1)
        text = text[:sc_start] + sc_body + text[sc_end:]

    # 2. Interactive high-score name entry in hallfame(1) when player makes top 10.
    old_hof_save = """        saveHighScoreFile();
    }

    _time = 0;""".replace("\n", newline)
    new_hof_save = """        {
            int new_rank = -1;
            for(i = 0; i < 10; i++)
            {
                if(topten[i])
                {
                    new_rank = i;
                    break;
                }
            }
            if(new_rank >= 0)
            {
                static const char charset[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_ ";
                int charset_len = (int)(sizeof(charset) - 1);
                char entry[9] = "KIRA    ";
                int pos = 0;
                int blink = 0;
                int name_done = 0;

                bothnewkeys = 0;
                while(!name_done)
                {
                    char hdr[64];
                    char sub[64];
                    int y0, slot_w = 16, total_w = 8 * 16, start_x, char_y, c;

                    snprintf(hdr, sizeof(hdr), Tr("NEW HIGH SCORE!"));
                    snprintf(sub, sizeof(sub), "RANK #%d  -  %" PRIu64, new_rank + 1, savescore.highsc[new_rank]);

                    y0 = (videomodes.vRes - (fontheight(3) + fontheight(0) * 3 + 40)) / 2;
                    font_printf((videomodes.hRes - font_string_width(3, "%s", hdr)) / 2, y0, 3, 0, "%s", hdr);
                    font_printf((videomodes.hRes - font_string_width(0, "%s", sub)) / 2, y0 + fontheight(3) + 10, 0, 0, "%s", sub);
                    font_printf((videomodes.hRes - font_string_width(0, "%s", Tr("ENTER YOUR NAME:"))) / 2, y0 + fontheight(3) + fontheight(0) + 20, 0, 0, "%s", Tr("ENTER YOUR NAME:"));

                    start_x = (videomodes.hRes - total_w) / 2;
                    char_y = y0 + fontheight(3) + fontheight(0) * 2 + 30;
                    for(c = 0; c < 8; c++)
                    {
                        char ch_buf[2] = { entry[c], 0 };
                        int is_sel = (c == pos);
                        int flash_on = ((blink / 10) % 2) == 0;
                        int ch_font = (is_sel && !flash_on) ? 0 : 3;
                        int cw = font_string_width(ch_font, "%s", ch_buf);
                        int cx = start_x + c * slot_w + (slot_w - cw) / 2;
                        int sx = start_x + c * slot_w + 1;
                        int sy = char_y + fontheight(3) + 2;

                        font_printf(cx, char_y, ch_font, 0, "%s", ch_buf);
                        if(is_sel && flash_on)
                        {
                            int left = start_x + c * slot_w;
                            int top = char_y - 3;
                            int right = left + slot_w - 1;
                            int bottom = sy + 2;
                            int layer = HUD_Z + 3;
                            spriteq_add_line(left, top, right, top, layer, color_yellow, NULL);
                            spriteq_add_line(right, top, right, bottom, layer, color_yellow, NULL);
                            spriteq_add_line(right, bottom, left, bottom, layer, color_yellow, NULL);
                            spriteq_add_line(left, bottom, left, top, layer, color_yellow, NULL);
                        }
                        else if(is_sel)
                        {
                            spriteq_add_line(sx, sy, sx + slot_w - 3, sy, HUD_Z + 3, color_yellow, NULL);
                        }
                    }

                    update(0, 0);
                    blink++;

                    if(bothnewkeys & FLAG_MOVEUP)
                    {
                        const char *pcur = strchr(charset, entry[pos]);
                        int idx = pcur ? (int)(pcur - charset) : 0;
                        idx = (idx + 1) % charset_len;
                        entry[pos] = charset[idx];
                        sound_play_sample(global_sample_list.beep, 0, savedata.effectvol, savedata.effectvol, 100);
                    }
                    else if(bothnewkeys & FLAG_MOVEDOWN)
                    {
                        const char *pcur = strchr(charset, entry[pos]);
                        int idx = pcur ? (int)(pcur - charset) : 0;
                        idx = (idx + charset_len - 1) % charset_len;
                        entry[pos] = charset[idx];
                        sound_play_sample(global_sample_list.beep, 0, savedata.effectvol, savedata.effectvol, 100);
                    }
                    else if(bothnewkeys & (FLAG_MOVERIGHT | FLAG_ATTACK))
                    {
                        if(pos < 7)
                        {
                            pos++;
                        }
                        else
                        {
                            name_done = 1;
                        }
                        sound_play_sample(global_sample_list.beep, 0, savedata.effectvol, savedata.effectvol, 100);
                    }
                    else if(bothnewkeys & (FLAG_MOVELEFT | FLAG_JUMP))
                    {
                        if(pos > 0)
                        {
                            pos--;
                        }
                        sound_play_sample(global_sample_list.beep, 0, savedata.effectvol, savedata.effectvol, 100);
                    }
                    else if(bothnewkeys & (FLAG_START | FLAG_ESC))
                    {
                        name_done = 1;
                        sound_play_sample(global_sample_list.beep, 0, savedata.effectvol, savedata.effectvol, 100);
                    }
                }

                for(i = 7; i >= 0 && entry[i] == ' '; i--)
                {
                    entry[i] = '\\0';
                }
                if(entry[0] == '\\0')
                {
                    strcpy(entry, "KIRA");
                }
                strncpy(savescore.hscoren[new_rank], entry, MAX_NAME_LEN - 1);
                savescore.hscoren[new_rank][MAX_NAME_LEN - 1] = '\\0';
            }
        }
        saveHighScoreFile();
    }

    _time = 0;""".replace("\n", newline)

    if "NEW HIGH SCORE!" not in text:
        if text.count(old_hof_save) != 1:
            raise RuntimeError(f"Expected one saveHighScoreFile block in hallfame in {engine}")
        text = text.replace(old_hof_save, new_hof_save, 1)

    if text != original:
        with engine.open("w", encoding="utf-8", newline="") as output_file:
            output_file.write(text)


def patch_remove_load_game_menu(source: Path) -> None:
    engine = source / "engine" / "openbor.c"
    with engine.open("r", encoding="utf-8", newline="") as input_file:
        text = input_file.read()
    original = text
    newline = "\r\n" if "\r\n" in text else "\n"

    old_menu = """        _menutextm(2, 1, 0, Tr("Choose Mode"));
        _menutextm((selector == 0), 3, 0, Tr("New Game"));
        _menutextm((selector == 1), 4, 0, Tr("Load Game"));
        _menutextm((selector == 2), 6, 0, Tr("Back"));""".replace("\n", newline)
    new_menu = """        _menutextm(2, 1, 0, Tr("Choose Mode"));
        _menutextm((selector == 0), 3, 0, Tr("New Game"));
        _menutextm((selector == 1), 5, 0, Tr("Back"));""".replace("\n", newline)

    if old_menu in text:
        text = text.replace(old_menu, new_menu, 1)

    old_wrap = """        if(selector < 0)
        {
            selector = 2;
        }
        if(selector > 2)
        {
            selector = 0;
        }""".replace("\n", newline)
    new_wrap = """        if(selector < 0)
        {
            selector = 1;
        }
        if(selector > 1)
        {
            selector = 0;
        }""".replace("\n", newline)

    if old_wrap in text:
        text = text.replace(old_wrap, new_wrap, 1)

    old_case = """            case 1:
                status = load_saved_game();
                if(status != -1)
                {
                    playgame(players, status, 1);
                    relback = 1;
                    quit = 1;
                }
                break;""".replace("\n", newline)
    if old_case in text:
        text = text.replace(old_case + newline, "", 1)

    if text != original:
        with engine.open("w", encoding="utf-8", newline="") as output_file:
            output_file.write(text)


def patch_arrow_keys_support(source: Path) -> None:
    control_c = source / "engine" / "sdl" / "control.c"
    with control_c.open("r", encoding="utf-8", newline="") as input_file:
        text = input_file.read()
    original = text
    newline = "\r\n" if "\r\n" in text else "\n"

    anchor = """\t\tfor(i = 0; i < JOY_MAX_INPUTS; i++)
\t\t{
\t\t\tt = pcontrols->settings[i];
\t\t\tif(t >= SDLK_FIRST && t < SDLK_LAST){
                if(keystate[t]) k |= (1<<i);
\t\t\t}
\t\t}""".replace("\n", newline)

    replacement = anchor + """

\t\tif(player == 0)
\t\t{
\t\t\tif(keystate[SDL_SCANCODE_UP])    k |= (1 << SDID_MOVEUP);
\t\t\tif(keystate[SDL_SCANCODE_DOWN])  k |= (1 << SDID_MOVEDOWN);
\t\t\tif(keystate[SDL_SCANCODE_LEFT])  k |= (1 << SDID_MOVELEFT);
\t\t\tif(keystate[SDL_SCANCODE_RIGHT]) k |= (1 << SDID_MOVERIGHT);
\t\t}""".replace("\n", newline)

    if "keystate[SDL_SCANCODE_UP]" not in text:
        if text.count(anchor) != 1:
            raise RuntimeError(f"Expected one keyboard scan loop in {control_c}")
        text = text.replace(anchor, replacement, 1)

    if text != original:
        with control_c.open("w", encoding="utf-8", newline="") as output_file:
            output_file.write(text)


def patch_default_video_scale(source: Path) -> None:
    engine = source / "engine" / "openbor.c"
    with engine.open("r", encoding="utf-8", newline="") as input_file:
        text = input_file.read()
    original = text

    old_scale = "savedata.hwscale = 1.0;"
    new_scale = "savedata.hwscale = 3.0;"
    if new_scale not in text:
        if text.count(old_scale) != 1:
            raise RuntimeError(f"Expected one default hwscale assignment in {engine}")
        text = text.replace(old_scale, new_scale, 1)

    if text != original:
        with engine.open("w", encoding="utf-8", newline="") as output_file:
            output_file.write(text)


def patch_remove_sound_show_titles(source: Path) -> None:
    engine = source / "engine" / "openbor.c"
    with engine.open("r", encoding="utf-8", newline="") as input_file:
        text = input_file.read()
    original = text
    newline = "\r\n" if "\r\n" in text else "\n"

    old_row = """        _menutext((selector == 4), col1, 2, Tr("Show Titles:"));
        _menutext((selector == 4), col2, 2, (savedata.showtitles ? Tr("Yes") : Tr("No")));
        _menutextm((selector == 5), 5, 0, Tr("Back"));""".replace("\n", newline)
    new_row = """        _menutextm((selector == 4), 5, 0, Tr("Back"));""".replace("\n", newline)

    if old_row in text:
        text = text.replace(old_row, new_row, 1)
    elif "_menutextm((selector == 4), 5, 0, Tr(" in text:
        pass
    else:
        raise RuntimeError(f"Could not find the Sound Options Back row in {engine}")

    old_bounds = """        if(selector < 0)
        {
            selector = 5;
        }
        if(selector > 5)
        {
            selector = 0;
        }""".replace("\n", newline)
    new_bounds = """        if(selector < 0)
        {
            selector = 4;
        }
        if(selector > 4)
        {
            selector = 0;
        }""".replace("\n", newline)

    if old_bounds in text:
        text = text.replace(old_bounds, new_bounds, 1)

    old_switch_case = """            case 4:
                savedata.showtitles = !savedata.showtitles;
                break;
""".replace("\n", newline)
    if old_switch_case in text:
        text = text.replace(old_switch_case, "", 1)

    if text != original:
        with engine.open("w", encoding="utf-8", newline="") as output_file:
            output_file.write(text)


def patch_center_press_start(source: Path) -> None:
    engine = source / "engine" / "openbor.c"
    with engine.open("r", encoding="utf-8", newline="") as input_file:
        text = input_file.read()
    original = text
    newline = "\r\n" if "\r\n" in text else "\n"

    old_ps = """            if((_time % global_config.game_speed) < (global_config.game_speed / 2))
            {
                _menutextm(0, 0, 0, Tr("PRESS START"));
            }""".replace("\n", newline)
    new_ps = """            if((_time % global_config.game_speed) < (global_config.game_speed / 2))
            {
                const char *ps = Tr("PRESS START");
                int psw = font_string_width(3, "%s", ps);
                font_printf((videomodes.hRes - psw) / 2, (videomodes.vRes - fontheight(3)) / 2, 3, 0, "%s", ps);
            }""".replace("\n", newline)

    if "font_string_width(3, \"%s\", ps)" not in text:
        if text.count(old_ps) != 1:
            raise RuntimeError(f"Expected one PRESS START block in {engine}")
        text = text.replace(old_ps, new_ps, 1)

    if text != original:
        with engine.open("w", encoding="utf-8", newline="") as output_file:
            output_file.write(text)


def patch_remove_select_ready_text(source: Path) -> None:
    engine = source / "engine" / "openbor.c"
    with engine.open("r", encoding="utf-8", newline="") as input_file:
        text = input_file.read()
    original = text

    old_ready = '\t\t\t\tfont_printf(psmenu[i][2], psmenu[i][3], 0, 0, Tr("Ready!"));'
    new_ready = "\t\t\t\t// Built-in Ready! label suppressed; data/scripts/updated.c draws centered READY overlay."
    if new_ready not in text:
        if text.count(old_ready) != 1:
            raise RuntimeError(f"Expected one built-in Ready! label in {engine}")
        text = text.replace(old_ready, new_ready, 1)

    if text != original:
        with engine.open("w", encoding="utf-8", newline="") as output_file:
            output_file.write(text)


def patch_player_hud_name_only(source: Path) -> None:
    engine = source / "engine" / "openbor.c"
    with engine.open("r", encoding="utf-8", newline="") as input_file:
        text = input_file.read()
    original = text
    newline = "\r\n" if "\r\n" in text else "\n"

    old_hud = """            tmp = player[i].score; //work around issue on 64bit where sizeof(long) != sizeof(int)
            if(!pscore[i][2] && !pscore[i][3] && !pscore[i][4] && !pscore[i][5])
            {
                font_printf(videomodes.shiftpos[i] + pscore[i][0], savedata.windowpos + pscore[i][1], pscore[i][6], 0, (scoreformat ? "%s - %09" PRIu64 : "%s - %" PRIu64), (char *)(player[i].ent->name), tmp);
            }
            else
            {
                font_printf(videomodes.shiftpos[i] + pscore[i][0], savedata.windowpos + pscore[i][1], pscore[i][6], 0, "%s", player[i].ent->name);
                font_printf(videomodes.shiftpos[i] + pscore[i][2], savedata.windowpos + pscore[i][3], pscore[i][6], 0, "-");
                font_printf(videomodes.shiftpos[i] + pscore[i][4], savedata.windowpos + pscore[i][5], pscore[i][6], 0, (scoreformat ? "%09" PRIu64 : "%" PRIu64), tmp);
            }""".replace("\n", newline)
    new_hud = """            (void)tmp; // HUD shows only player name without score suffix
            font_printf(videomodes.shiftpos[i] + pscore[i][0], savedata.windowpos + pscore[i][1], pscore[i][6], 0, "%s", (char *)(player[i].ent->name));""".replace("\n", newline)

    if new_hud not in text:
        if text.count(old_hud) != 1:
            raise RuntimeError(f"Expected one player HUD score/name block in {engine}")
        text = text.replace(old_hud, new_hud, 1)

    if text != original:
        with engine.open("w", encoding="utf-8", newline="") as output_file:
            output_file.write(text)


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: patch_openbor_controls.py OPENBOR_SOURCE SETTINGS_FILE")

    source = Path(sys.argv[1])
    patched_files = (
        source / "engine" / "sdl" / "control.h",
        source / "engine" / "sdl" / "control.c",
        source / "engine" / "openbor.h",
        source / "engine" / "openbor.c",
        source / "engine" / "source" / "gamelib" / "spriteq.c",
    )
    before = {path: path.read_bytes() for path in patched_files}

    patch_keyboard_defaults(source)
    patch_arrow_keys_support(source)
    patch_menu_text_macro(source)
    patch_center_press_start(source)
    patch_default_video_scale(source)
    patch_remove_sound_show_titles(source)
    patch_openbor_pause_menu(source)
    patch_openbor_stage_complete(source)
    patch_openbor_high_score_entry(source)
    patch_remove_load_game_menu(source)
    patch_entity_sprite_bounds(source)
    patch_sprite_queue_lookup(source)
    patch_remove_select_ready_text(source)
    patch_player_hud_name_only(source)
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
