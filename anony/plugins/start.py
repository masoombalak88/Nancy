
# Copyright (c) 2025 AnonymousX1025
# Licensed under the MIT License.
# This file is part of AnonXMusic

import asyncio

from pyrogram import enums, filters, types

from anony import app, config, db, lang
from anony.helpers import buttons, utils
from anony.helpers.start_ui import generate_start_image


# ==========================================
#                  HELP
# ==========================================

@app.on_message(
    filters.command(["help"])
    & filters.private
    & ~app.bl_users
)
@lang.language()
async def _help(_, message: types.Message):

    await message.reply_text(
        text=message.lang["help_menu"],
        reply_markup=buttons.help_markup(message.lang),
    )


# ==========================================
#             NANCY PREMIUM START
# ==========================================

@app.on_message(filters.command(["start"]))
@lang.language()
async def start(_, message: types.Message):

    # Blacklisted user check
    if (
        message.from_user.id in app.bl_users
        and message.from_user.id not in db.notified
    ):
        return await message.reply_text(
            message.lang["bl_user_notify"]
        )

    # Start help command
    if (
        len(message.command) > 1
        and message.command[1] == "help"
    ):
        return await _help(_, message)

    # Detect private or group
    private = (
        message.chat.type == enums.ChatType.PRIVATE
    )

    # Get user's name
    user_name = (
        message.from_user.first_name
        if message.from_user
        else "Music Lover"
    )

    # Generate Nancy welcome image
    photo = generate_start_image(user_name)

    # Get inline keyboard
    key = buttons.start_key(
        message.lang,
        private
    )

    # Send premium start UI
    try:
        await message.reply_photo(
            photo=photo,
            caption=f"💜 Welcome to {app.name}",
            reply_markup=key,
        )
    finally:
        photo.close()

    # ======================================
    #          DATABASE REGISTRATION
    # ======================================

    if private:

        if await db.is_user(message.from_user.id):
            return

        await utils.send_log(message)
        await db.add_user(message.from_user.id)

    else:

        if await db.is_chat(message.chat.id):
            return

        await utils.send_log(message, True)
        await db.add_chat(message.chat.id)


# ==========================================
#             GROUP SETTINGS
# ==========================================

@app.on_message(
    filters.command(["playmode", "settings"])
    & filters.group
    & ~app.bl_users
)
@lang.language()
async def settings(_, message: types.Message):

    admin_only = await db.get_play_mode(
        message.chat.id
    )

    cmd_delete = await db.get_cmd_delete(
        message.chat.id
    )

    _language = await db.get_lang(
        message.chat.id
    )

    await message.reply_text(
        text=message.lang["start_settings"].format(
            message.chat.title
        ),
        reply_markup=buttons.settings_markup(
            message.lang,
            admin_only,
            cmd_delete,
            _language,
            message.chat.id,
        ),
    )


# ==========================================
#          NEW GROUP MEMBER HANDLER
# ==========================================

@app.on_message(
    filters.new_chat_members,
    group=7
)
@lang.language()
async def _new_member(_, message: types.Message):

    if message.chat.type != enums.ChatType.SUPERGROUP:
        return await message.chat.leave()

    await asyncio.sleep(3)

    for member in message.new_chat_members:

        if member.id == app.id:

            if await db.is_chat(message.chat.id):
                return

            await utils.send_log(
                message,
                True
            )

            await db.add_chat(
                message.chat.id
            )
