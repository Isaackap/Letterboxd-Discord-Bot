import logging
from collections import defaultdict

import psycopg2

from config import db_password, db_port


my_logger = logging.getLogger("mybot")


def get_db_connection():
    return psycopg2.connect(
        host="localhost",
        database="discordbotdb",
        user="postgres",
        password=db_password,
        port=db_port,
    )


# Check whether a command was used in the server's configured channel
def check_channel(channel_id, guild_id):
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute(
                """SELECT channel_id
                   FROM server_channels
                   WHERE server_id = %s""",
                (guild_id,),
            )
            channel = cur.fetchone()

        if not channel:
            return "no_exist", None

        stored_channel_id = channel[0]
        if channel_id != stored_channel_id:
            return "no_match", stored_channel_id

        return "ok", stored_channel_id
    except psycopg2.Error as e:
        my_logger.error(f"Error in 'check channel' function: {e}")
    finally:
        if conn:
            conn.close()


# Return diary subscriptions grouped by Letterboxd profile
def get_diary_subscriptions():
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute(
                """SELECT sc.channel_id, sc.server_id, du.profile_name,
                          du.last_entry, du.profile_url, du.profile_image
                   FROM server_channels sc
                   JOIN diary_users du ON sc.server_id = du.server_id"""
            )
            rows = cur.fetchall()
    finally:
        if conn:
            conn.close()

    subscriptions = defaultdict(list)
    for channel_id, server_id, profile_name, last_entry, profile_url, profile_image in rows:
        subscriptions[profile_name].append(
            (channel_id, server_id, last_entry, profile_url, profile_image)
        )
    return subscriptions


# Persist successful diary deliveries in one transaction
def update_last_entries(updates):
    if not updates:
        return

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.executemany(
                """UPDATE diary_users
                   SET last_entry = %s, updated_at = now()
                   WHERE profile_name = %s AND server_id = %s""",
                updates,
            )
        conn.commit()
    except Exception:
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()
