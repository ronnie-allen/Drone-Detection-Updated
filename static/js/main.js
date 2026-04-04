// ===================================
// Airborne Threat Detection System
// Client-Side JavaScript
// ===================================

document.addEventListener("DOMContentLoaded", function () {
  const dropZone = document.getElementById("dropZone");
  const videoInput = document.getElementById("videoInput");
  const uploadForm = document.getElementById("uploadForm");
  const fileInfo = document.getElementById("fileInfo");
  const processBtn = document.getElementById("processBtn");
  const progressSection = document.getElementById("progressSection");

  let selectedFile = null;

  // Click to upload
  dropZone.addEventListener("click", () => {
    videoInput.click();
  });

  // File selection
  videoInput.addEventListener("change", (e) => {
    handleFileSelect(e.target.files[0]);
  });

  // Drag and drop
  dropZone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropZone.classList.add("dragover");
  });

  dropZone.addEventListener("dragleave", () => {
    dropZone.classList.remove("dragover");
  });

  dropZone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropZone.classList.remove("dragover");

    const file = e.dataTransfer.files[0];
    handleFileSelect(file);
  });

  // Handle file selection
  function handleFileSelect(file) {
    if (!file) return;

    // Validate file type
    const allowedTypes = [
      "video/mp4",
      "video/avi",
      "video/x-msvideo",
      "video/quicktime",
    ];
    if (!allowedTypes.includes(file.type)) {
      alert("Invalid file type. Please upload MP4, AVI, or MOV files.");
      return;
    }

    // Validate file size (500MB max)
    const maxSize = 500 * 1024 * 1024;
    if (file.size > maxSize) {
      alert("File too large. Maximum size is 500MB.");
      return;
    }

    selectedFile = file;

    // Display file info
    document.getElementById("fileName").textContent = file.name;
    document.getElementById("fileSize").textContent = formatFileSize(file.size);
    fileInfo.style.display = "flex";
    processBtn.disabled = false;

    // Hide drop zone content
    dropZone.querySelector(".drop-zone-content").style.display = "none";
  }

  // Remove file
  document.getElementById("removeFile").addEventListener("click", () => {
    selectedFile = null;
    videoInput.value = "";
    fileInfo.style.display = "none";
    processBtn.disabled = true;
    dropZone.querySelector(".drop-zone-content").style.display = "block";
  });

  // Form submission
  uploadForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    if (!selectedFile) {
      alert("Please select a video file.");
      return;
    }

    // Show progress section
    progressSection.style.display = "block";
    processBtn.disabled = true;

    // Prepare form data
    const formData = new FormData();
    formData.append("video", selectedFile);

    try {
      // Step 1: Uploading
      updateProgress(10, "Uploading video...", 1);

      // Upload and process - this will take a while
      // Add a 30-minute timeout (video processing can be slow)
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 30 * 60 * 1000); // 30 minutes
      
      const response = await fetch("/upload", {
        method: "POST",
        body: formData,
        signal: controller.signal
      });
      
      clearTimeout(timeoutId);

      // Step 2: Processing started
      updateProgress(40, "Running YOLOv10 detection...", 2);

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || "Upload failed");
      }

      // Step 3: Getting results
      updateProgress(70, "Analyzing threat patterns...", 3);
      
      const result = await response.json();

      // Step 4: Complete
      updateProgress(95, "Generating annotated video...", 4);

      if (result.success) {
        updateProgress(100, "Processing complete!", 4);
        await sleep(500);

        // Redirect to results page with data
        const resultsData = encodeURIComponent(JSON.stringify(result));
        window.location.href = `/results?data=${resultsData}`;
      } else {
        throw new Error(result.error || "Processing failed");
      }
    } catch (error) {
      console.error("Error:", error);
      let errorMessage = error.message;
      
      // Better error messages
      if (error.name === 'AbortError') {
        errorMessage = "Processing timeout (>30 minutes). Try a shorter video or reduce quality.";
      } else if (errorMessage.includes('Failed to fetch')) {
        errorMessage = "Network error. Check if the server is still running.";
      }
      
      alert(`Error: ${errorMessage}`);
      progressSection.style.display = "none";
      processBtn.disabled = false;
    }
  });

  // Update progress UI
  function updateProgress(percent, text, step) {
    document.getElementById("progressFill").style.width = percent + "%";
    document.getElementById("progressText").textContent = text;

    // Update step indicators
    for (let i = 1; i <= 4; i++) {
      const stepEl = document.getElementById(`step${i}`);
      if (i <= step) {
        stepEl.classList.add("active");
      } else {
        stepEl.classList.remove("active");
      }
    }
  }

  // Utility functions
  function formatFileSize(bytes) {
    if (bytes === 0) return "0 Bytes";
    const k = 1024;
    const sizes = ["Bytes", "KB", "MB", "GB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + " " + sizes[i];
  }

  function sleep(ms) {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }
});
