// camera_mark.js
const startMarkBtn = document.getElementById("startMarkBtn");
const stopMarkBtn = document.getElementById("stopMarkBtn");
const markVideo = document.getElementById("markVideo");
const markStatus = document.getElementById("markStatus");
const recognizedList = document.getElementById("recognizedList");

let markStream = null;
let markInterval = null;
let recognizedIds = new Set();
let previousFrame = null;
let frameBuffer = [];
const REQUIRED_FRAMES = 3; // Need 3 consistent frames for liveness
const MOTION_THRESHOLD = 1000; // Pixel difference threshold

startMarkBtn.addEventListener("click", async () => {
  startMarkBtn.disabled = true;
  stopMarkBtn.disabled = false;
  try {
    markStream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 } });
    markVideo.srcObject = markStream;
    await markVideo.play();
    markStatus.innerText = "Scanning...";
    markInterval = setInterval(captureAndRecognize, 1200);
  } catch (err) {
    alert("Camera error: " + err.message);
    startMarkBtn.disabled = false;
    stopMarkBtn.disabled = true;
  }
});

stopMarkBtn.addEventListener("click", () => {
  if (markInterval) clearInterval(markInterval);
  if (markStream) markStream.getTracks().forEach(t => t.stop());
  startMarkBtn.disabled = false;
function detectMotion(currentImageData) {
  if (!previousFrame) {
    previousFrame = currentImageData;
    return true; // First frame, assume motion
  }
  
  let diffPixels = 0;
  const data1 = previousFrame.data;
  const data2 = currentImageData.data;
  
  // Sample every 4th pixel for performance
  for (let i = 0; i < data1.length; i += 16) {
    const diff = Math.abs(data1[i] - data2[i]) + 
                 Math.abs(data1[i+1] - data2[i+1]) + 
                 Math.abs(data1[i+2] - data2[i+2]);
    if (diff > 30) diffPixels++;
  }
  
  previousFrame = currentImageData;
  return diffPixels > MOTION_THRESHOLD;
}

async function captureAndRecognize() {
  const canvas = document.createElement("canvas");
  canvas.width = markVideo.videoWidth || 640;
  canvas.height = markVideo.videoHeight || 480;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(markVideo, 0, 0, canvas.width, canvas.height);
  
  // Liveness check: Detect motion
  const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
  const hasMotion = detectMotion(imageData);
  
  if (!hasMotion) {
    markStatus.innerText = "⚠️ No motion detected - Please move slightly";
    return;
  }
  
  const blob = await new Promise(r => canvas.toBlob(r, "image/jpeg", 0.85));
  
  // Multi-frame verification: Store frames
  frameBuffer.push(blob);
  if (frameBuffer.length < REQUIRED_FRAMES) {
    markStatus.innerText = `Verifying liveness... (${frameBuffer.length}/${REQUIRED_FRAMES})`;
    return;
  }
  
  // Send all frames for verification
  const fd = new FormData();
  frameBuffer.forEach((frame, idx) => {
    fd.append("frames", frame, `frame_${idx}.jpg`);
  });
  
  try {
    const res = await fetch("/recognize_face", { method: "POST", body: fd });
    const j = await res.json();
    if (j.recognized) {
      markStatus.innerText = `✓ Recognized: ${j.name} (conf ${Math.round(j.confidence*100)}%)`;
      if (!recognizedIds.has(j.student_id)) {
        recognizedIds.add(j.student_id);
        const li = document.createElement("li");
        li.className = "list-group-item list-group-item-success";
        li.innerText = `✓ ${j.name} — ${new Date().toLocaleTimeString()}`;
        recognizedList.prepend(li);
      }
      frameBuffer = []; // Reset after successful recognition
    } else {
      if (j.error) markStatus.innerText = `✗ Not recognized: ${j.error}`;
      else markStatus.innerText = `✗ Not recognized`;
      frameBuffer = frameBuffer.slice(-1); // Keep last frame only
    }
  } catch (err) {
    console.error(err);
    frameBuffer = []kStatus.innerText = `Not recognized: ${j.error}`;
      else markStatus.innerText = `Not recognized`;
    }
  } catch (err) {
    console.error(err);
  }
}
