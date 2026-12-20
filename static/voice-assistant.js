
document.addEventListener("DOMContentLoaded", function () {

    const speakButton = document.getElementById("speakDashboard");
    const stopButton = document.getElementById("stopVoice");
    const voiceStatus = document.getElementById("voiceStatus");

    if (!speakButton || !stopButton) return;

    const messages = {
        English: {
            start: "Hello! Welcome to MedGuard.",
            total: "You have {total} medicines.",
            safe: "{safe} medicines are safe.",
            expiring: "{expiring} medicines are expiring within 30 days.",
            expired: "{expired} medicines have expired.",
            end: "Please check your medicine expiry dates regularly. Stay healthy and safe."
        },
        Telugu: {
            start: "నమస్కారం! మెడ్ గార్డ్ కు స్వాగతం.",
            total: "మీ దగ్గర {total} మందులు ఉన్నాయి.",
            safe: "{safe} మందులు సురక్షితంగా ఉన్నాయి.",
            expiring: "{expiring} మందులు 30 రోజులలో గడువు ముగియనున్నాయి.",
            expired: "{expired} మందుల గడువు ముగిసింది.",
            end: "దయచేసి మందుల గడువు తేదీలను క్రమం తప్పకుండా తనిఖీ చేయండి. ఆరోగ్యంగా ఉండండి."
        },
        Hindi: {
            start: "नमस्ते! मेडगार्ड में आपका स्वागत है।",
            total: "आपके पास {total} दवाइयाँ हैं।",
            safe: "{safe} दवाइयाँ सुरक्षित हैं।",
            expiring: "{expiring} दवाइयों की समय सीमा 30 दिनों के भीतर समाप्त होगी।",
            expired: "{expired} दवाइयों की समय सीमा समाप्त हो चुकी है।",
            end: "कृपया नियमित रूप से दवाइयों की समाप्ति तिथि जाँचें। स्वस्थ और सुरक्षित रहें।"
        },
        Tamil: {
            start: "வணக்கம்! மெட்கார்டுக்கு வரவேற்கிறோம்.",
            total: "உங்களிடம் {total} மருந்துகள் உள்ளன.",
            safe: "{safe} மருந்துகள் பாதுகாப்பாக உள்ளன.",
            expiring: "{expiring} மருந்துகளின் காலாவதி தேதி 30 நாட்களுக்குள் வருகிறது.",
            expired: "{expired} மருந்துகள் காலாவதியாகிவிட்டன.",
            end: "மருந்துகளின் காலாவதி தேதியை தவறாமல் சரிபார்க்கவும். ஆரோக்கியமாக இருங்கள்."
        },
        Kannada: {
            start: "ನಮಸ್ಕಾರ! ಮೆಡ್‌ಗಾರ್ಡ್‌ಗೆ ಸ್ವಾಗತ.",
            total: "ನಿಮ್ಮ ಬಳಿ {total} ಔಷಧಿಗಳಿವೆ.",
            safe: "{safe} ಔಷಧಿಗಳು ಸುರಕ್ಷಿತವಾಗಿವೆ.",
            expiring: "{expiring} ಔಷಧಿಗಳ ಅವಧಿ 30 ದಿನಗಳೊಳಗೆ ಮುಗಿಯುತ್ತದೆ.",
            expired: "{expired} ಔಷಧಿಗಳ ಅವಧಿ ಮುಗಿದಿದೆ.",
            end: "ದಯವಿಟ್ಟು ಔಷಧಿಗಳ ಮುಕ್ತಾಯ ದಿನಾಂಕವನ್ನು ನಿಯಮಿತವಾಗಿ ಪರಿಶೀಲಿಸಿ. ಆರೋಗ್ಯವಾಗಿರಿ."
        }
    };

    const languageCodes = {
        English: "en-IN",
        Telugu: "te-IN",
        Hindi: "hi-IN",
        Tamil: "ta-IN",
        Kannada: "kn-IN"
    };

    function getLanguage() {
        const selector = document.getElementById("notificationLanguage");
        return selector && messages[selector.value]
            ? selector.value
            : "English";
    }

    function getMedicineCounts() {
        const dataElement = document.getElementById("medicineData");

        if (!dataElement) {
            throw new Error("Medicine data was not found in index.html.");
        }

        const medicines = JSON.parse(dataElement.textContent || "[]");

        let safe = 0;
        let expiring = 0;
        let expired = 0;

        medicines.forEach(function (medicine) {
            let days = Number(medicine.days_left);

            if (!Number.isFinite(days) && medicine.expiry_date) {
                const expiry = new Date(medicine.expiry_date + "T00:00:00");
                const today = new Date();
                today.setHours(0, 0, 0, 0);
                days = Math.ceil((expiry - today) / 86400000);
            }

            if (medicine.status &&
                String(medicine.status).toLowerCase().includes("expired")) {
                expired++;
            } else if (days <= 0) {
                expired++;
            } else if (days <= 30) {
                expiring++;
            } else {
                safe++;
            }
        });

        return {
            total: medicines.length,
            safe: safe,
            expiring: expiring,
            expired: expired
        };
    }

    function speakDashboard() {
        if (!("speechSynthesis" in window)) {
            voiceStatus.textContent =
                "Voice is not supported in this browser.";
            return;
        }

        try {
            const language = getLanguage();
            const words = messages[language];
            const counts = getMedicineCounts();

            let message = [
                words.start,
                words.total.replace("{total}", counts.total),
                words.safe.replace("{safe}", counts.safe),
                words.expiring.replace("{expiring}", counts.expiring),
                words.expired.replace("{expired}", counts.expired),
                words.end
            ].join(" ");

            window.speechSynthesis.cancel();

            const speech = new SpeechSynthesisUtterance(message);
            speech.lang = languageCodes[language];
            speech.rate = 0.9;
            speech.pitch = 1;

            speech.onstart = function () {
                voiceStatus.textContent = "🔊 Speaking...";
            };

            speech.onend = function () {
                voiceStatus.textContent = "Summary completed.";
            };

            speech.onerror = function () {
                voiceStatus.textContent =
                    "Voice playback failed. Check your browser audio.";
            };

            window.speechSynthesis.speak(speech);

        } catch (error) {
            console.error("Voice assistant error:", error);
            voiceStatus.textContent = error.message;
        }
    }

    speakButton.addEventListener("click", speakDashboard);

    stopButton.addEventListener("click", function () {
        window.speechSynthesis.cancel();
        voiceStatus.textContent = "Voice stopped.";
    });

});
