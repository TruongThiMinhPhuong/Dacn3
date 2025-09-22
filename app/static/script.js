let video = document.getElementById('video');
let canvas = document.getElementById('canvas');
let ctx = canvas.getContext('2d');
let textResult = document.getElementById('textResult');
let currentText = "";
let stream = null;
let recognitionInterval;
let isProcessing = false;

function toggleCamera() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    alert('Trình duyệt của bạn không hỗ trợ truy cập camera. Hãy dùng Chrome hoặc Safari bản mới nhất!');
    return;
  }
  const button = document.querySelector('button[onclick="toggleCamera()"]');
  if (!stream) {
    button.textContent = '🎥 Đang mở camera...';
    navigator.mediaDevices.getUserMedia({ video: true })
      .then(s => {
        stream = s;
        video.srcObject = stream;
        startRecognition();
        button.textContent = '🎥 Tắt Camera';
      })
      .catch(err => {
        alert('Không thể mở camera: ' + err);
        button.textContent = '🎥 Bật Camera';
      });
  } else {
    stopCamera();
    button.textContent = '🎥 Bật Camera';
  }
}

function stopCamera() {
  if (stream) {
    stream.getTracks().forEach(track => track.stop());
    stream = null;
    clearInterval(recognitionInterval);
    video.srcObject = null;
  }
}

function startRecognition() {
  recognitionInterval = setInterval(() => {
    if (!isProcessing && video.readyState === video.HAVE_ENOUGH_DATA) {
      isProcessing = true;
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
      canvas.toBlob(sendToModel, 'image/jpeg', 0.8);
    }
  }, 1500);
}

function sendToModel(blob) {
  let formData = new FormData();
  formData.append('image', blob);

  fetch('/predict', {
    method: 'POST',
    body: formData
  })
  .then(res => {
    if (!res.ok) throw new Error('Lỗi kết nối server');
    return res.json();
  })
  .then(data => {
    if (data.letter) {
      currentText += data.letter;
      textResult.textContent = currentText;

      // Highlight the new letter briefly
      const lastLetter = document.createElement('span');
      lastLetter.textContent = data.letter;
      lastLetter.style.color = '#4CAF50';
      lastLetter.style.fontWeight = 'bold';
      textResult.appendChild(lastLetter);
      
      setTimeout(() => {
        lastLetter.style.color = '';
        lastLetter.style.fontWeight = '';
      }, 1000);

      // Phát âm chữ cái
      const utter = new SpeechSynthesisUtterance(data.letter);
      utter.lang = 'vi-VN';
      speechSynthesis.speak(utter);
    }
  })
  .catch(err => {
    console.error('Lỗi nhận diện:', err);
  })
  .finally(() => {
    isProcessing = false;
  });
}

function clearText() {
  currentText = "";
  textResult.textContent = "";
  // Thêm hiệu ứng xóa
  textResult.style.opacity = '0';
  setTimeout(() => {
    textResult.style.opacity = '1';
  }, 300);
}

function speakText() {
  if (!currentText) {
    alert('Chưa có văn bản để đọc!');
    return;
  }
  const utter = new SpeechSynthesisUtterance(currentText);
  utter.lang = 'vi-VN';
  speechSynthesis.speak(utter);
}

function sendLog() {
  if (!currentText) {
    alert('Chưa có văn bản để gửi!');
    return;
  }
  
  const button = document.querySelector('button[onclick="sendLog()"]');
  const originalText = button.textContent;
  button.textContent = '📤 Đang gửi...';
  button.disabled = true;

  fetch('/log_prediction', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ letter: currentText })
  })
  .then(res => {
    if (!res.ok) throw new Error('Lỗi kết nối server');
    return res.json();
  })
  .then(data => {
    alert("Đã gửi log thành công!");
    clearText(); // Tự động xóa sau khi gửi thành công
  })
  .catch(err => {
    alert("Lỗi gửi log: " + err);
  })
  .finally(() => {
    button.textContent = originalText;
    button.disabled = false;
  });
}

// Thêm xử lý khi đóng trang
window.addEventListener('beforeunload', () => {
  stopCamera();
});
