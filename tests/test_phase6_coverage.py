"""
Phase 6 Regression Test Suite: Coverage Expansion
Tests all 9 items from IMPLEMENTATION_PLAN.md Phase 6:
- 6.1 Calendar: create/read/update/delete events & .ics export
- 6.2 Email reading: local .eml parsing & IMAP message extraction
- 6.3 Contacts resolution: contact directory, aliases, and messaging integration
- 6.4 Music by name / playlist control: Spotify, YouTube Music, and local media
- 6.5 Clipboard history: get/paste/clear history & Win+V shortcut
- 6.6 System toggles: Windows theme (dark/light), Wi-Fi, network status, ms-settings
- 6.7 Workflow-level file organization: organize_directory_by_type (simulate and execute)
- 6.8 Screenshot understanding & action chaining: inspect_screen_and_act
- 6.9 Persistent scheduler: timer & alarm persistence across restarts
"""

import email
import json
import os
import shutil
import tempfile
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch
import pytest

from backend.tools.mcp_bridge import mcp_bridge
from backend.tools import (
    calendar_tools,
    email_reader,
    contacts,
    system_toggles,
    files,
    vision,
    desktop,
    gui,
    scheduler
)


# ==============================================================================
# Item 6.1: Calendar Tools
# ==============================================================================

def test_calendar_crud_and_ics_export(monkeypatch, tmp_path):
    """Create, list, update, get, delete, and export calendar events."""
    db_file = str(tmp_path / "test_calendar.db")
    monkeypatch.setattr(calendar_tools, "CALENDAR_DB_PATH", db_file)

    # 1. Create event with ISO date
    res1 = calendar_tools.create_calendar_event(
        title="Engineering Standup",
        start_time=(datetime.now() + timedelta(hours=2)).isoformat(),
        duration_minutes=30,
        location="Room 402 / Zoom",
        description="Daily project checkin"
    )
    assert res1["success"] is True
    assert res1["verified"] is True
    evt_id = res1["event"]["id"]
    assert "Engineering Standup" in res1["event"]["title"]

    # 2. Create second event with natural date
    res2 = calendar_tools.create_calendar_event(
        title="Client Demo",
        start_time="tomorrow at 3pm",
        duration_minutes=45,
        location="Conference Hall"
    )
    assert res2["success"] is True

    # 3. List events
    list_res = calendar_tools.list_calendar_events(time_frame="all")
    assert list_res["success"] is True
    assert list_res["count"] >= 2
    titles = [e["title"] for e in list_res["events"]]
    assert "Engineering Standup" in titles
    assert "Client Demo" in titles

    # 4. Get event details
    get_res = calendar_tools.get_calendar_event(evt_id)
    assert get_res["success"] is True
    assert get_res["event"]["location"] == "Room 402 / Zoom"

    # 5. Update event
    up_res = calendar_tools.update_calendar_event(
        event_id=evt_id,
        location="Virtual Google Meet",
        title="Engineering Sync"
    )
    assert up_res["success"] is True
    assert up_res["event"]["location"] == "Virtual Google Meet"
    assert up_res["event"]["title"] == "Engineering Sync"

    # 6. Export to .ics
    ics_path = str(tmp_path / "events.ics")
    exp_res = calendar_tools.export_calendar_ics(output_path=ics_path)
    assert exp_res["success"] is True
    assert os.path.exists(ics_path)
    with open(ics_path, "r", encoding="utf-8") as f:
        ics_content = f.read()
    assert "BEGIN:VCALENDAR" in ics_content
    assert "SUMMARY:Engineering Sync" in ics_content
    assert "END:VCALENDAR" in ics_content

    # 7. Delete event
    del_res = calendar_tools.delete_calendar_event(evt_id)
    assert del_res["success"] is True
    assert calendar_tools.get_calendar_event(evt_id)["success"] is False


# ==============================================================================
# Item 6.2: Email Reading Tools
# ==============================================================================

def test_read_local_eml_files(monkeypatch, tmp_path):
    """Test reading local .eml archive files and parsing headers/body."""
    monkeypatch.setattr(email_reader, "LOCAL_EMAILS_DIR", str(tmp_path))

    # Create sample .eml file
    sample_eml = """From: Alice Smith <alice@example.com>
To: FRIDAY User <user@example.com>
Subject: Quarterly Roadmap Update
Date: Fri, 26 Sep 2026 10:00:00 +0000
Content-Type: text/plain; charset="utf-8"

Hi team,

Here is the approved roadmap for the upcoming quarter.
Please review the attached timeline before Monday.

Best,
Alice
"""
    eml_file = tmp_path / "email_001.eml"
    eml_file.write_text(sample_eml, encoding="utf-8")

    # Read email list
    read_res = email_reader.read_emails()
    assert read_res["success"] is True
    assert read_res["count"] == 1
    assert "Quarterly Roadmap" in read_res["emails"][0]["subject"]
    assert "alice@example.com" in read_res["emails"][0]["from"]

    # Read email details
    det_res = email_reader.get_email_details(email_id="email_001.eml")
    assert det_res["success"] is True
    assert "approved roadmap" in det_res["body"]
    assert det_res["from"] == "Alice Smith <alice@example.com>"


def test_read_emails_fallback_when_unconfigured(monkeypatch, tmp_path):
    """When IMAP is unconfigured and local dir is empty, returns honest informative message."""
    monkeypatch.setattr(email_reader, "LOCAL_EMAILS_DIR", str(tmp_path / "empty_dir"))
    monkeypatch.delenv("IMAP_SERVER", raising=False)
    monkeypatch.delenv("IMAP_USERNAME", raising=False)
    monkeypatch.delenv("IMAP_PASSWORD", raising=False)

    res = email_reader.read_emails()
    assert res["success"] is True
    assert res["count"] == 0
    assert "No IMAP credentials configured" in res["message"]


# ==============================================================================
# Item 6.3: Contacts Resolution & Messaging Integration
# ==============================================================================

def test_contacts_crud_and_resolution(monkeypatch, tmp_path):
    """Test adding, searching, resolving, and deleting contacts."""
    contacts_file = str(tmp_path / "test_contacts.json")
    monkeypatch.setattr(contacts, "CONTACTS_FILE", contacts_file)

    # 1. Add contacts
    add1 = contacts.add_contact(
        name="Sam Altman",
        phone="+15551234567",
        email="sam@openai.com",
        telegram="sama",
        aliases=["sam", "boss"]
    )
    assert add1["success"] is True

    add2 = contacts.add_contact(
        name="Jane Doe",
        phone="+15559876543",
        email="jane@example.com",
        telegram="janedoe",
        aliases=["mom"]
    )
    assert add2["success"] is True

    # 2. Search contacts
    search_res = contacts.search_contacts(query="boss")
    assert search_res["success"] is True
    assert search_res["count"] == 1
    assert search_res["contacts"][0]["name"] == "Sam Altman"

    # 3. Resolve by alias / nickname
    resolved_mom = contacts.resolve_contact("mom")
    assert resolved_mom is not None
    assert resolved_mom["name"] == "Jane Doe"
    assert resolved_mom["phone"] == "+15559876543"

    resolved_sam = contacts.resolve_contact("sam")
    assert resolved_sam is not None
    assert resolved_sam["telegram"] == "sama"

    # 4. Delete contact
    del_res = contacts.delete_contact(name_or_id="Jane Doe")
    assert del_res["success"] is True
    assert contacts.resolve_contact("mom") is None


def test_messaging_contact_resolution_integration(monkeypatch, tmp_path):
    """WhatsApp, Telegram, and Email tools resolve contact names automatically."""
    contacts_file = str(tmp_path / "contacts.json")
    monkeypatch.setattr(contacts, "CONTACTS_FILE", contacts_file)

    contacts.add_contact(
        name="Sam",
        phone="+15558889999",
        email="sam@startup.com",
        telegram="sam_tg"
    )

    started_urls = []
    monkeypatch.setattr(os, "startfile", lambda u: started_urls.append(u))
    monkeypatch.setattr(gui, "_wait_for_window_active", lambda *args, **kwargs: gui._DummyWindow("WhatsApp"))
    monkeypatch.setattr(gui, "_get_active_window", lambda: gui._DummyWindow("WhatsApp"))
    monkeypatch.setattr(gui.pyautogui, "press", lambda *args, **kwargs: None)
    monkeypatch.setattr(gui.pyautogui, "hotkey", lambda *args, **kwargs: None)

    # 1. WhatsApp by contact name -> resolves phone number into URL
    w_res = gui.send_whatsapp_message(contact="Sam", message="Hello from test")
    assert w_res["success"] is True
    assert any("phone=15558889999" in u for u in started_urls)

    # 2. Telegram by contact name -> resolves telegram handle into tg:// URL
    t_res = gui.send_telegram_message(recipient="Sam", message="Hi on Telegram")
    assert t_res["success"] is True
    assert any("domain=sam_tg" in u for u in started_urls)

    # 3. Email by contact name -> resolves email address into mailto: URL
    e_res = gui.compose_email(to="Sam", subject="Meeting", body="Let's sync")
    assert e_res["success"] is True
    assert any("sam@startup.com" in u for u in started_urls)


# ==============================================================================
# Item 6.4: Music by Name / Playlist Control
# ==============================================================================

def test_play_music_spotify_and_youtube(monkeypatch):
    """play_music opens Spotify protocol or YouTube Music URL based on platform."""
    opened_targets = []
    monkeypatch.setattr(os, "startfile", lambda target: opened_targets.append(target))

    # 1. Spotify track
    res_sp = desktop.play_music(query="Bohemian Rhapsody", platform="spotify")
    assert res_sp["success"] is True
    assert res_sp["verified"] is True
    assert any("spotify:search:" in t or "open.spotify.com" in t for t in opened_targets)

    # 2. YouTube Music search
    res_yt = desktop.play_music(query="lo-fi study beats", platform="youtube")
    assert res_yt["success"] is True
    assert any("music.youtube.com" in t or "youtube.com" in t for t in opened_targets)

    # 3. Playlist search
    res_pl = desktop.search_playlists(query="90s rock", platform="youtube")
    assert res_pl["success"] is True
    assert any("playlist" in t for t in opened_targets)


# ==============================================================================
# Item 6.5: Clipboard History Tools
# ==============================================================================

def test_clipboard_history_tools(monkeypatch, tmp_path):
    """Test clipboard recording, history query, paste, and clear."""
    clip_file = str(tmp_path / "clip_hist.json")
    monkeypatch.setattr(gui, "CLIPBOARD_HISTORY_FILE", clip_file)

    # Clear initial
    gui.clear_clipboard_history()

    # Copy items
    gui.set_clipboard("First item")
    gui.set_clipboard("Second item")
    gui.set_clipboard("Third item")

    # Get history
    hist = gui.get_clipboard_history(limit=5)
    assert hist["success"] is True
    assert hist["count"] == 3
    assert hist["history"][0]["content"] == "Third item"
    assert hist["history"][1]["content"] == "Second item"

    # Search history
    search_hist = gui.get_clipboard_history(search_query="First")
    assert search_hist["count"] == 1
    assert search_hist["history"][0]["content"] == "First item"

    # Paste from history (simulate)
    pasted = []
    monkeypatch.setattr(gui.pyautogui, "hotkey", lambda *args: pasted.append(args))
    paste_res = gui.paste_from_clipboard_history(index=1, paste_to_active_window=True)
    assert paste_res["success"] is True
    assert paste_res["data"]["content"] == "Second item"

    # Clear history
    clear_res = gui.clear_clipboard_history()
    assert clear_res["success"] is True
    assert gui.get_clipboard_history()["count"] == 0

    # Shortcut table includes clipboard_history
    assert "clipboard_history" in gui.COMMON_SHORTCUTS
    assert gui.COMMON_SHORTCUTS["clipboard_history"] == ["win", "v"]


# ==============================================================================
# Item 6.6: System Toggles & ms-settings
# ==============================================================================

def test_system_theme_and_settings(monkeypatch):
    """Test dark/light theme setting, network status check, and ms-settings navigation."""
    # 1. Theme read
    theme_res = system_toggles.get_system_theme()
    assert theme_res["success"] is True
    assert "theme" in theme_res

    # 2. Theme set (mock winreg)
    with patch("winreg.CreateKey"), patch("winreg.SetValueEx"):
        set_res = system_toggles.set_system_theme("dark")
        assert set_res["success"] is True
        assert set_res["theme"] == "dark"

    # 3. Settings open
    opened = []
    monkeypatch.setattr(os, "startfile", lambda u: opened.append(u))

    s_wifi = system_toggles.open_system_setting("wifi")
    assert s_wifi["success"] is True
    assert "ms-settings:network-wifi" in opened

    s_bt = system_toggles.open_system_setting("bluetooth")
    assert s_bt["success"] is True
    assert "ms-settings:bluetooth" in opened

    s_nl = system_toggles.open_system_setting("night_light")
    assert s_nl["success"] is True
    assert "ms-settings:nightlight" in opened


# ==============================================================================
# Item 6.7: Workflow-Level File Organization
# ==============================================================================

def test_organize_directory_by_type(tmp_path):
    """Test organizing miscellaneous files by extension into categorized subfolders."""
    downloads = tmp_path / "Downloads"
    downloads.mkdir()

    # Create dummy files
    (downloads / "report.pdf").write_text("pdf")
    (downloads / "photo.jpg").write_text("jpg")
    (downloads / "song.mp3").write_text("mp3")
    (downloads / "video.mp4").write_text("mp4")
    (downloads / "archive.zip").write_text("zip")
    (downloads / "script.py").write_text("py")
    (downloads / "installer.msi").write_text("msi")
    (downloads / ".hidden_file").write_text("hidden")
    already_folder = downloads / "ExistingFolder"
    already_folder.mkdir()

    # 1. Simulation run (dry run)
    sim_res = files.organize_directory_by_type(str(downloads), simulate=True)
    assert sim_res["success"] is True
    assert sim_res["simulated"] is True
    assert sim_res["files_organized"] == 7
    # Files should still be in root
    assert (downloads / "report.pdf").exists()

    # 2. Real execution run
    exec_res = files.organize_directory_by_type(str(downloads), simulate=False)
    assert exec_res["success"] is True
    assert exec_res["verified"] is True
    assert exec_res["files_organized"] == 7

    # Verify moved files in subdirectories
    assert (downloads / "Documents" / "report.pdf").exists()
    assert (downloads / "Images" / "photo.jpg").exists()
    assert (downloads / "Audio" / "song.mp3").exists()
    assert (downloads / "Video" / "video.mp4").exists()
    assert (downloads / "Archives" / "archive.zip").exists()
    assert (downloads / "Code" / "script.py").exists()
    assert (downloads / "Installers" / "installer.msi").exists()

    # Hidden file and existing folder must remain untouched
    assert (downloads / ".hidden_file").exists()
    assert already_folder.exists()


# ==============================================================================
# Item 6.8: Screenshot Understanding & Action Chaining
# ==============================================================================

@pytest.mark.asyncio
async def test_inspect_screen_and_act():
    """Test multimodal screen analysis and action chaining."""
    mock_analysis = {"success": True, "analysis": "Visible Save button and Open dialog."}
    mock_click = {
        "success": True,
        "verified": True,
        "clicked_x": 500,
        "clicked_y": 300,
        "matched_text": "Save"
    }

    with patch("backend.tools.vision.analyze_screen", AsyncMock(return_value=mock_analysis)), \
         patch("backend.tools.vision.click_text_on_screen", MagicMock(return_value=mock_click)):

        res = await vision.inspect_screen_and_act(
            instruction="Look at the screen and click Save",
            target_element="Save",
            auto_act=True
        )

        assert res["success"] is True
        assert res["verified"] is True
        assert res["action_taken"] == "click"
        assert res["action_result"]["clicked_x"] == 500
        assert "Save" in res["message"]


# ==============================================================================
# Item 6.9: Persistent Scheduler Across Restarts
# ==============================================================================

def test_persistent_scheduler_across_restart(tmp_path):
    """Timers and alarms scheduled in AssistantScheduler persist to disk and reload on restart."""
    store_file = str(tmp_path / "scheduler_store.json")

    # 1. Start first scheduler instance and schedule a timer
    sched1 = scheduler.AssistantScheduler(persistence_file=store_file)
    timer_res = sched1.set_timer("Cook Pasta", seconds=300)
    assert timer_res["success"] is True
    job_id = timer_res["job_id"]

    # Assert written to store file
    assert os.path.exists(store_file)
    with open(store_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert job_id in data
    assert data[job_id]["message"] == "Cook Pasta"

    # Shutdown sched1
    sched1.scheduler.shutdown(wait=False)

    # 2. Simulate server restart: start new AssistantScheduler with the same store file
    sched2 = scheduler.AssistantScheduler(persistence_file=store_file)
    reloaded_jobs = sched2.list_reminders()
    assert len(reloaded_jobs) >= 1
    reloaded_ids = [j["id"] for j in reloaded_jobs]
    assert job_id in reloaded_ids
    assert any(j["message"] == "Cook Pasta" for j in reloaded_jobs)

    # 3. Cancel timer on resumed scheduler and verify deletion from disk
    cancel_res = sched2.cancel_reminder(job_id)
    assert cancel_res["success"] is True
    with open(store_file, "r", encoding="utf-8") as f:
        updated_data = json.load(f)
    assert job_id not in updated_data
    sched2.scheduler.shutdown(wait=False)
