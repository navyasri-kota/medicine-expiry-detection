
/* =========================================
   MEDGUARD - NOTIFICATION SYSTEM
   Dashboard Notifications + Browser Voice
   ========================================= */

const reminderDays = [30, 15, 7, 3, 1, 0];

const languageCodes = {
    English: "en-IN",
    Telugu: "te-IN",
    Hindi: "hi-IN",
    Tamil: "ta-IN",
    Kannada: "kn-IN"
};

const messages = {
    English: {
        expired: "Warning! Your medicine has expired.",
        today: "Your medicine expires today.",
        upcoming: "Your medicine will expire in",
        days: "days. Please plan to replace it."
    },

    Telugu: {
        expired: "హెచ్చరిక! మీ మందు గడువు ముగిసింది.",
        today: "మీ మందు గడువు ఈరోజుతో ముగుస్తుంది.",
        upcoming: "మీ మందు గడువు ఇంకా",
        days: "రోజుల్లో ముగుస్తుంది. దయచేసి కొత్త మందును ఏర్పాటు చేసుకోండి."
    },

    Hindi: {
        expired: "चेतावनी! आपकी दवा की समय सीमा समाप्त हो गई है।",
        today: "आपकी दवा आज समाप्त हो रही है।",
        upcoming: "आपकी दवा की समय सीमा",
        days: "दिनों में समाप्त हो जाएगी। कृपया नई दवा की व्यवस्था करें।"
    },

    Tamil: {
        expired: "எச்சரிக்கை! உங்கள் மருந்தின் காலாவதி தேதி முடிந்துவிட்டது.",
        today: "உங்கள் மருந்து இன்றுடன் காலாவதியாகிறது.",
        upcoming: "உங்கள் மருந்து இன்னும்",
        days: "நாட்களில் காலாவதியாகும். புதிய மருந்தை ஏற்பாடு செய்யுங்கள்."
    },

    Kannada: {
        expired: "ಎಚ್ಚರಿಕೆ! ನಿಮ್ಮ ಔಷಧಿಯ ಅವಧಿ ಮುಗಿದಿದೆ.",
        today: "ನಿಮ್ಮ ಔಷಧಿಯ ಅವಧಿ ಇಂದೇ ಮುಗಿಯುತ್ತದೆ.",
        upcoming: "ನಿಮ್ಮ ಔಷಧಿಯ ಅವಧಿ ಇನ್ನೂ",
        days: "ದಿನಗಳಲ್ಲಿ ಮುಗಿಯುತ್ತದೆ. ದಯವಿಟ್ಟು ಹೊಸ ಔಷಧಿಯನ್ನು ವ್ಯವಸ್ಥೆ ಮಾಡಿ."
    }
};

/* =========================================
   GET SELECTED LANGUAGE
   ========================================= */

function getLanguage() {
    const selector = document.getElementById("notificationLanguage");

    return selector && languageCodes[selector.value]
        ? selector.value
        : "English";
}

/* =========================================
   CREATE VOICE MESSAGE
   ========================================= */

function createVoiceMessage(medicine, days, language) {

    const text = messages[language] || messages.English;

    let message = "";

    if (days < 0) {
        message = text.expired;
    } else if (days === 0) {
        message = text.today;
    } else {
        message = `${text.upcoming} ${days} ${text.days}`;
    }

    return `${medicine.name}. ${message}`;
}

/* =========================================
   BROWSER TEXT TO SPEECH
   ========================================= */

function speakMessage(message, language = "English") {

    if (!("speechSynthesis" in window)) {
        alert("Your browser does not support voice announcements. Please use Google Chrome.");
        return;
    }

    const speech = window.speechSynthesis;

    // Stop previous announcement
    speech.cancel();

    const lang = languageCodes[language] || "en-IN";

    const utterance = new SpeechSynthesisUtterance(message);

    utterance.lang = lang;
    utterance.rate = 0.85;
    utterance.pitch = 1;
    utterance.volume = 1;

    function selectVoice() {

        const voices = speech.getVoices();

        const selectedVoice =
            voices.find(voice =>
                voice.lang.toLowerCase() === lang.toLowerCase()
            ) ||
            voices.find(voice =>
                voice.lang.toLowerCase().startsWith(
                    lang.split("-")[0].toLowerCase()
                )
            );

        if (selectedVoice) {
            utterance.voice = selectedVoice;
        }

        utterance.onerror = function(event) {
            console.error("Voice error:", event.error);
        };

        speech.speak(utterance);
    }

    if (speech.getVoices().length > 0) {
        selectVoice();
    } else {
        // Wait for browser voices
        const handleVoices = function() {
            speech.onvoiceschanged = null;
            selectVoice();
        };

        speech.onvoiceschanged = handleVoices;

        // Fallback
        setTimeout(function() {
            if (!speech.speaking && !speech.pending) {
                speech.onvoiceschanged = null;
                selectVoice();
            }
        }, 1000);
    }
}

/* =========================================
   CALCULATE DAYS LEFT
   ========================================= */

function calculateDaysLeft(expiryDate) {

    if (!expiryDate) {
        return null;
    }

    const parts = expiryDate.split("-");

    if (parts.length !== 3) {
        return null;
    }

    const expiry = new Date(
        Number(parts[0]),
        Number(parts[1]) - 1,
        Number(parts[2])
    );

    const today = new Date();

    today.setHours(0, 0, 0, 0);
    expiry.setHours(0, 0, 0, 0);

    return Math.round(
        (expiry.getTime() - today.getTime()) /
        (1000 * 60 * 60 * 24)
    );
}

/* =========================================
   NOTIFICATION HISTORY
   ========================================= */

function getNotificationHistory() {

    try {
        return JSON.parse(
            localStorage.getItem("medguardNotifications") || "[]"
        );
    } catch (error) {
        return [];
    }
}

function saveNotificationHistory(history) {

    localStorage.setItem(
        "medguardNotifications",
        JSON.stringify(history)
    );
}

/* =========================================
   DISPLAY NOTIFICATION
   ========================================= */

function showNotification(medicine, days, language) {

    const list = document.getElementById("notificationList");

    if (!list) {
        console.error("Notification list not found.");
        return;
    }

    const message = createVoiceMessage(
        medicine,
        days,
        language
    );

    // Remove empty placeholder
    const emptyMessage = list.querySelector(":scope > p");

    if (emptyMessage) {
        emptyMessage.remove();
    }

    const item = document.createElement("div");
    item.className = "notification-item";

    const messageText = document.createElement("span");
    messageText.textContent = message;

    const speakButton = document.createElement("button");
    speakButton.type = "button";
    speakButton.textContent = "🔊 Speak";

    // Voice plays only after user clicks
    speakButton.addEventListener("click", function() {
        speakMessage(message, language);
    });

    item.appendChild(messageText);
    item.appendChild(speakButton);

    list.prepend(item);

    // Save notification history
    const history = getNotificationHistory();

    history.unshift({
        medicine: medicine.name,
        daysLeft: days,
        language: language,
        message: message,
        date: new Date().toISOString()
    });

    saveNotificationHistory(history.slice(0, 50));
}

/* =========================================
   CHECK MEDICINE EXPIRY REMINDERS
   ========================================= */

function checkMedicineReminders() {

    const dataElement = document.getElementById("medicineData");

    if (!dataElement) {
        alert("Medicine data was not found.");
        return;
    }

    let medicines = [];

    try {
        medicines = JSON.parse(dataElement.textContent);
    } catch (error) {
        console.error("Unable to read medicine data:", error);
        alert("Unable to load medicine information.");
        return;
    }

    if (!Array.isArray(medicines)) {
        alert("Medicine data format is incorrect.");
        return;
    }

    const language = getLanguage();

    let count = 0;

    medicines.forEach(function(medicine) {

        const days = calculateDaysLeft(medicine.expiry_date);

        if (days === null) {
            return;
        }

        if (!reminderDays.includes(days)) {
            return;
        }

        const reminderKey =
            `medguard_${medicine.id}_${days}_${new Date().toDateString()}`;

        // Avoid showing the same reminder repeatedly
        if (localStorage.getItem(reminderKey)) {
            return;
        }

        showNotification(medicine, days, language);

        localStorage.setItem(reminderKey, "true");

        count++;
    });

    if (count === 0) {
        const list = document.getElementById("notificationList");

        if (list && list.children.length === 0) {
            list.innerHTML =
                "<p>No new expiry reminders. Your medicines are being monitored.</p>";
        }
    }
}

/* =========================================
   INITIALIZE NOTIFICATION SYSTEM
   ========================================= */

document.addEventListener("DOMContentLoaded", function() {

    const checkButton = document.getElementById("checkReminders");

    if (checkButton) {
        checkButton.addEventListener(
            "click",
            checkMedicineReminders
        );
    }

    // Automatically check when dashboard opens
    checkMedicineReminders();

});
