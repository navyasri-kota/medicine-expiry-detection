
document.addEventListener("DOMContentLoaded", () => {

  // ---------------- OPEN AND CLOSE MODALS ----------------

  const openers = document.querySelectorAll("[data-open-modal]");
  const closers = document.querySelectorAll("[data-close-modal]");

  openers.forEach(button => {
    button.addEventListener("click", () => {
      const modal = document.getElementById(button.dataset.openModal);
      if (modal) modal.classList.add("show");
    });
  });

  closers.forEach(button => {
    button.addEventListener("click", () => {
      button.closest(".modal-backdrop")?.classList.remove("show");
    });
  });

  document.querySelectorAll(".modal-backdrop").forEach(backdrop => {
    backdrop.addEventListener("click", event => {
      if (event.target === backdrop) {
        backdrop.classList.remove("show");
      }
    });
  });


  // ---------------- SEARCH MEDICINES ----------------

  const search = document.getElementById("globalSearch");

  search?.addEventListener("input", () => {

    const query = search.value.toLowerCase().trim();

    document.querySelectorAll("#medicineRows tr[data-search]").forEach(row => {

      row.style.display = row.dataset.search
        .toLowerCase()
        .includes(query) ? "" : "none";

    });

  });


  // ---------------- MOBILE MENU ----------------

  document.getElementById("menuToggle")?.addEventListener("click", () => {

    document.getElementById("sidebar")?.classList.toggle("sidebar-open");

  });


  // ---------------- CAMERA SCANNING ----------------

  const cameraInput = document.getElementById("cameraInput");
  const scanImage = document.getElementById("scanImage");
  const openCamera = document.getElementById("openCamera");
  const cameraStatus = document.getElementById("cameraStatus");

  // Open device camera
  openCamera?.addEventListener("click", () => {

    cameraInput?.click();

  });

  // Transfer captured image to existing upload input
  cameraInput?.addEventListener("change", () => {

    if (!cameraInput.files || !cameraInput.files.length) {
      return;
    }

    const capturedImage = cameraInput.files[0];

    if (!capturedImage.type.startsWith("image/")) {

      if (cameraStatus) {
        cameraStatus.textContent = "Please capture a valid image.";
      }

      cameraInput.value = "";
      return;
    }

    const transfer = new DataTransfer();

    transfer.items.add(capturedImage);

    if (scanImage) {
      scanImage.files = transfer.files;
    }

    if (cameraStatus) {
      cameraStatus.textContent =
        "Camera photo selected: " + capturedImage.name +
        ". Click Scan Image to process it.";
    }

  });


  // ---------------- OCR IMAGE SCANNING ----------------

  const scanForm = document.getElementById("scanForm");

  scanForm?.addEventListener("submit", async event => {

    event.preventDefault();

    const file = scanImage?.files?.[0];

    const resultBox = document.getElementById("scanResult");

    if (!file) {

      resultBox.textContent = "Please upload or capture a medicine image first.";

      return;
    }

    // Check image type
    if (!["image/png", "image/jpeg"].includes(file.type)) {

      resultBox.textContent = "Please use a PNG, JPG or JPEG image.";

      return;
    }

    // Send image to Flask
    const data = new FormData();

    data.append("image", file);

    resultBox.textContent = "Scanning medicine image... Please wait.";

    try {

      const response = await fetch("/scan", {
        method: "POST",
        body: data
      });

      const result = await response.json();

      if (!response.ok || !result.success) {

        resultBox.textContent =
          result.message || "Could not scan the image.";

        return;
      }


      // ---------------- GET OCR RESULTS ----------------

      const dates = result.dates || {};

      const expiryDate = dates.expiry_date || "";
      const manufactureDate = dates.manufacturing_date || "";

      const extractedText = result.ocr_text || "No text detected.";


      // ---------------- SAVE IMAGE PATH ----------------

      const savedImagePath = document.getElementById("savedImagePath");

      if (savedImagePath) {
        savedImagePath.value = result.filename || result.image_path || "";
      }


      // ---------------- DISPLAY OCR RESULTS ----------------

      resultBox.innerHTML = "";

      const message = document.createElement("p");

      message.textContent = result.message || "Scan completed.";

      const extracted = document.createElement("pre");

      extracted.textContent = extractedText;

      const manufacture = document.createElement("p");

      manufacture.textContent =
        "Manufacturing Date: " + (manufactureDate || "Not detected");

      const expiry = document.createElement("p");

      expiry.textContent =
        "Expiry Date: " + (expiryDate || "Not detected");

      resultBox.append(
        message,
        extracted,
        manufacture,
        expiry
      );


      // ---------------- FILL MEDICINE FORM ----------------

      const medicineForm = document.getElementById("medicineForm");

      if (medicineForm) {

        const expiryInput =
          medicineForm.querySelector('[name="expiry_date"]');

        const manufactureInput =
          medicineForm.querySelector('[name="manufacture_date"]');

        // Fill only detected dates.
        // User must verify them before saving.
        if (expiryInput && expiryDate) {
          expiryInput.value = expiryDate;
        }

        if (manufactureInput && manufactureDate) {
          manufactureInput.value = manufactureDate;
        }

      }


      // ---------------- OPEN ADD MEDICINE FORM ----------------

      document.getElementById("scanModal")?.classList.remove("show");

      document.getElementById("addModal")?.classList.add("show");


      // Focus expiry field if detected
      if (expiryDate) {

        const expiryInput =
          document.querySelector('#medicineForm [name="expiry_date"]');

        expiryInput?.focus();

      }

      alert(
        "OCR scan completed! Check the medicine name, manufacturing date and expiry date carefully before saving."
      );

    }

    catch (error) {

      console.error("OCR Error:", error);

      resultBox.textContent =
        "Connection or scanning error. Check that Flask is running.";

    }

  });

});
