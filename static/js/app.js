document.addEventListener("DOMContentLoaded", () => {
  const toast = document.getElementById("xp-toast");
  const reminderToast = document.getElementById("in-app-reminder");
  const params = new URLSearchParams(window.location.search);

  const showToast = (msg) => {
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add("show");
    setTimeout(() => toast.classList.remove("show"), 1500);
  };

  const showReminder = (msg) => {
    if (!reminderToast) return;
    reminderToast.textContent = msg;
    reminderToast.classList.add("show");
    setTimeout(() => reminderToast.classList.remove("show"), 3200);
  };

  if (params.get("just_completed") === "1") {
    const xp = params.get("xp_gain") || "0";
    const gold = params.get("gold_gain") || "0";
    showToast(`+${xp} XP · +${gold}`);
    params.delete("just_completed");
    params.delete("xp_gain");
    params.delete("gold_gain");
    history.replaceState({}, "", `${location.pathname}${params.toString() ? "?" + params.toString() : ""}`);
  }

  const fileInput = document.getElementById("profile-image-input");
  const saveBtn = document.getElementById("save-avatar-btn");
  const removeBtn = document.getElementById("remove-avatar-btn");
  const preview = document.getElementById("avatar-preview");
  const dropZone = document.getElementById("avatar-drop-zone");
  let pendingFile = null;

  const applyAvatar = (url) => document.querySelectorAll(".player-avatar-img").forEach((i) => (i.src = url));
  const supported = (name) => /\.(png|jpg|jpeg|webp)$/i.test(name || "");

  if (fileInput && saveBtn && removeBtn && preview && dropZone) {
    fileInput.addEventListener("change", () => {
      const f = fileInput.files?.[0];
      if (!f || !supported(f.name)) return showToast("Use PNG/JPG/JPEG/WEBP");
      if (f.size > 5 * 1024 * 1024) return showToast("Max 5MB");
      pendingFile = f;
      preview.src = URL.createObjectURL(f);
    });

    saveBtn.addEventListener("click", async () => {
      const f = pendingFile || fileInput.files?.[0];
      if (!f) return showToast("Choose an image first");
      const fd = new FormData();
      fd.append("profile_image", f);
      saveBtn.disabled = true;
      try {
        const res = await fetch("/upload-profile-image", { method: "POST", body: fd });
        const data = await res.json();
        if (!res.ok || !data.ok) return showToast(data.error || "Upload failed");
        applyAvatar(data.image_url);
        showToast("Avatar updated");
      } catch {
        showToast("Upload failed");
      } finally {
        saveBtn.disabled = false;
      }
    });

    removeBtn.addEventListener("click", async () => {
      const res = await fetch("/remove-profile-image", { method: "POST" });
      const data = await res.json();
      if (data?.ok) {
        applyAvatar(data.image_url);
        showToast("Avatar reset");
      }
    });

    dropZone.addEventListener("dragover", (e) => {
      e.preventDefault();
      dropZone.classList.add("drag-active");
    });
    dropZone.addEventListener("dragleave", () => dropZone.classList.remove("drag-active"));
    dropZone.addEventListener("drop", (e) => {
      e.preventDefault();
      dropZone.classList.remove("drag-active");
      const f = e.dataTransfer.files?.[0];
      if (!f || !supported(f.name)) return showToast("Use PNG/JPG/JPEG/WEBP");
      pendingFile = f;
      preview.src = URL.createObjectURL(f);
      showToast("Preview ready");
    });
  }

  const fab = document.querySelector(".fab");
  if (fab) {
    fab.addEventListener("click", () => {
      const top = document.querySelector("#top");
      if (top) top.scrollIntoView({ behavior: "smooth" });
    });
  }

  // Schedule-aware reminders using browser notifications with in-app fallback.
  const scheduleRaw = document.body.dataset.schedule || "{}";
  const notifRaw = document.body.dataset.notificationSettings || "{}";
  let schedule = {};
  let notif = {};
  try { schedule = JSON.parse(scheduleRaw); } catch {}
  try { notif = JSON.parse(notifRaw); } catch {}

  const toMinutes = (hhmm) => {
    if (!hhmm || !hhmm.includes(":")) return null;
    const [h, m] = hhmm.split(":").map(Number);
    if (Number.isNaN(h) || Number.isNaN(m)) return null;
    return h * 60 + m;
  };
  const nowMinutes = () => {
    const d = new Date();
    return d.getHours() * 60 + d.getMinutes();
  };
  const isInRange = (value, start, end) => {
    if (start === null || end === null) return false;
    if (start <= end) return value >= start && value <= end;
    return value >= start || value <= end;
  };
  const onceKey = (key) => `reminder_${new Date().toISOString().slice(0, 10)}_${key}`;

  const browserOn = Number(notif.browser_enabled || 0) === 1;
  const inAppOn = Number(notif.in_app_enabled || 1) === 1;
  const quietStart = toMinutes(notif.quiet_hours_start || schedule.work_start || "08:00");
  const quietEnd = toMinutes(notif.quiet_hours_end || schedule.work_end || "17:00");

  const reminderTimes = (() => {
    try {
      const raw = schedule.reminder_times_json || '["07:20","12:10","17:30","21:30"]';
      const arr = JSON.parse(raw);
      return Array.isArray(arr) ? arr : [];
    } catch {
      return ["07:20", "12:10", "17:30", "21:30"];
    }
  })();

  const canNotify = () => "Notification" in window && Notification.permission === "granted";
  const tryBrowserNotify = (msg) => {
    if (!browserOn || !canNotify()) return false;
    try {
      new Notification("Life RPG", { body: msg, icon: "/static/images/app_icon.svg" });
      return true;
    } catch {
      return false;
    }
  };

  const sendReminder = (key, msg, allowDuringQuiet = false) => {
    if (localStorage.getItem(onceKey(key))) return;
    const minute = nowMinutes();
    if (!allowDuringQuiet && isInRange(minute, quietStart, quietEnd)) return;
    const shown = tryBrowserNotify(msg);
    if (!shown && inAppOn) showReminder(msg);
    localStorage.setItem(onceKey(key), "1");
  };

  if (browserOn && "Notification" in window && Notification.permission === "default") {
    Notification.requestPermission().catch(() => {});
  }

  const checkReminders = () => {
    const minute = nowMinutes();
    reminderTimes.forEach((t, i) => {
      const target = toMinutes(t);
      if (target !== null && Math.abs(minute - target) <= 1) {
        const messages = [
          "Even heroes train daily.",
          "Small steps create legendary results.",
          "Consistency beats motivation.",
          "Today's training builds tomorrow's power."
        ];
        sendReminder(`time_${i}`, messages[i % messages.length]);
      }
    });

    const completedToday = Number(document.body.dataset.completedToday || 0);
    const streakReminderOn = Number(notif.streak_reminder_enabled || 0) === 1;
    if (streakReminderOn && completedToday === 0 && minute >= 18 * 60) {
      sendReminder("streak_guard", "Protect your streak with one small quest tonight.");
    }
  };

  if (document.body.dataset.phase) {
    checkReminders();
    setInterval(checkReminders, 60 * 1000);
  }

  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/static/js/sw.js").catch(() => {});
  }
});
