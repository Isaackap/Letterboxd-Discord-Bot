import logging

import discord
from discord import Embed


my_logger = logging.getLogger("mybot")


def build_embed_message(data, profile_url, profile_name, profile_image):
    try:
        (
            _,
            film_title,
            film_release,
            film_rating,
            film_review,
            diary_url,
            film_rewatch,
            film_poster,
            _,
        ) = data
        embed_list = []

        if isinstance(film_title, str):
            film_title = [film_title]
            film_release = [film_release]
            film_rating = [film_rating]
            film_review = [film_review]
            diary_url = [diary_url]
            film_rewatch = [film_rewatch]
            film_poster = [film_poster]

        latest_entry = film_title[0]

        for i in range(len(film_title)):
            title = film_title[i]
            release = film_release[i]
            rating = film_rating[i]
            review = film_review[i]
            diary = diary_url[i]
            rewatch = film_rewatch[i]
            poster_url = film_poster[i]

            if rating == "0":
                embedded_rating = "*No rating provided.*"
            else:
                try:
                    float_rating = float(rating)
                    stars = int(float_rating)
                    half_star = float_rating % 1 >= 0.5

                    embedded_rating = (
                        "<:47925letterboxd1star:1400770061404340234>" * stars
                    )
                    if half_star:
                        embedded_rating += (
                            "<:79899letterboxdhalfstar:1400770001237184575>"
                        )
                except ValueError:
                    embedded_rating = "*Invalid rating format.*"

            embed = Embed(
                title=f"{title} ({release})",
                description=embedded_rating,
                url=diary,
                color=0x1DB954,
            )

            if poster_url:
                embed.set_thumbnail(url=poster_url)

            if not rewatch:
                embed.set_author(
                    name=f"{profile_name} Watched 🎦",
                    url=profile_url,
                    icon_url=profile_image,
                )
            else:
                embed.set_author(
                    name=f"{profile_name} Rewatched 🔁",
                    url=profile_url,
                    icon_url=profile_image,
                )

            if review:
                embed.add_field(name="Review", value=review, inline=False)

            embed_list.append(embed)

        return embed_list, latest_entry
    except Exception as e:
        my_logger.error(f"Error in 'build_embed_message': {e}")


# Resolve a channel from Discord's local cache before making an API call
async def get_text_channel(bot, channel_id, server_id, channel_cache):
    if channel_id in channel_cache:
        return channel_cache[channel_id]

    channel = bot.get_channel(channel_id)
    if channel is None:
        try:
            channel = await bot.fetch_channel(channel_id)
        except discord.NotFound:
            my_logger.warning(f"Channel {channel_id} not found.")
            channel_cache[channel_id] = None
            return None
        except discord.Forbidden:
            my_logger.warning(
                f"Missing permissions to access channel {channel_id} of server {server_id}"
            )
            channel_cache[channel_id] = None
            return None
        except Exception as e:
            my_logger.error(f"Error fetching channel {channel_id}: {e}")
            return None

    if not isinstance(channel, discord.TextChannel):
        my_logger.warning(f"Channel {channel_id} is not a text channel.")
        channel = None

    channel_cache[channel_id] = channel
    return channel
