// ===================================
// CONFIGURACIÓN INICIAL
// ===================================
const API_BASE = 'http://localhost:5000/api';
let currentMode = 'webcam';
let isRunning = false;
let videoStream = null;
let detectionData = [];
let roiPoints = [];
let startTime = null;
let frameCount = 0;

// Elementos DOM
const elements = {
    btnWebcam: document.getElementById('btnWebcam'),
    btnVideo: document.getElementById('btnVideo'),
    btnBatch: document.getElementById('btnBatch'),
    btnStart: document.getElementById('btnStart'),
    btnStop: document.getElementById('btnStop'),
    btnDownloadCSV: document.getElementById('btnDownloadCSV'),
    videoElement: document.getElementById('videoElement'),
    canvas: document.getElementById('canvas'),
    logContent: document.getElementById('logContent'),
    confidence: document.getElementById('confidence'),
    confidenceValue: document.getElementById('confidenceValue'),
    useFaceRecognition: document.getElementById('useFaceRecognition'),
    inputFilename: document.getElementById('inputFilename'),
    inputROI: document.getElementById('inputROI'),
    countInROI: document.getElementById('countInROI'),
    totalCounted: document.getElementById('totalCounted'),
    faceCount: document.getElementById('faceCount'),
    fps: document.getElementById('fps'),
    runtime: document.getElementById('runtime'),
    roiSection: document.getElementById('roiSection'),
    roiCanvas: document.getElementById('roiCanvas'),
    btnConfirmROI: document.getElementById('btnConfirmROI'),
    btnResetROI: document.getElementById('btnResetROI'),
    roiPointCount: document.getElementById('roiPointCount'),
    btnClearLog: document.getElementById('btnClearLog'),
    loadingSpinner: document.getElementById('loadingSpinner')
};

// ===================================
// FUNCIONES DE LOGGING
// ===================================
function addLog(message, type = 'info') {
    const timestamp = new Date().toLocaleTimeString();
    const entry = document.createElement('div');
    entry.className = `log-entry log-${type}`;
    entry.innerHTML = `<span class="log-timestamp">[${timestamp}]</span> ${message}`;
    elements.logContent.insertBefore(entry, elements.logContent.firstChild);
    
    // Limitar a 100 entradas
    while (elements.logContent.children.length > 100) {
        elements.logContent.removeChild(elements.logContent.lastChild);
    }
}

function updateStats(data) {
    elements.countInROI.textContent = data.count_in_roi || 0;
    elements.totalCounted.textContent = data.total_counted || 0;
    elements.faceCount.textContent = data.face_count || 0;
    elements.fps.textContent = (data.fps || 0).toFixed(1);
}

function updateRuntime() {
    if (!startTime) return;
    const elapsed = Math.floor((Date.now() - startTime) / 1000);
    const minutes = Math.floor(elapsed / 60);
    const seconds = elapsed % 60;
    elements.runtime.textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;
}

// ===================================
// MANEJO DE MODOS
// ===================================
function setMode(mode) {
    currentMode = mode;
    
    // Actualizar botones
    document.querySelectorAll('.mode-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.closest('.mode-btn').classList.add('active');
    
    // Mostrar/ocultar secciones
    if (mode === 'video') {
        elements.roiSection.classList.remove('hidden');
    } else {
        elements.roiSection.classList.add('hidden');
        roiPoints = [];
    }
    
    addLog(`Modo cambiado a: ${mode.toUpperCase()}`, 'info');
}

// ===================================
// MANEJO DE CONTROLES
// ===================================
elements.confidence.addEventListener('input', (e) => {
    const value = parseFloat(e.target.value);
    elements.confidenceValue.textContent = Math.round(value * 100) + '%';
});

elements.btnClearLog.addEventListener('click', () => {
    elements.logContent.innerHTML = '';
    addLog('Registro limpiado', 'info');
});

// Cambio de modo
[elements.btnWebcam, elements.btnVideo, elements.btnBatch].forEach(btn => {
    btn.addEventListener('click', setMode);
});

// ===================================
// ROI SELECTOR
// ===================================
class ROISelector {
    constructor(canvasElement) {
        this.canvas = canvasElement;
        this.ctx = canvasElement.getContext('2d');
        this.points = [];
        this.image = null;
        this.scale = 1;
        
        this.canvas.addEventListener('click', (e) => this.handleClick(e));
        this.canvas.addEventListener('contextmenu', (e) => {
            e.preventDefault();
            if (this.points.length > 0) {
                this.points.pop();
                this.draw();
                updateROIDisplay();
            }
        });
    }
    
    async loadImage(videoPath) {
        try {
            const response = await fetch(`${API_BASE}/get-frame`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ video_path: videoPath })
            });
            
            if (!response.ok) throw new Error('No se pudo cargar el frame');
            
            const blob = await response.blob();
            const url = URL.createObjectURL(blob);
            
            const img = new Image();
            img.onload = () => {
                this.image = img;
                this.fitCanvasToImage();
                this.draw();
            };
            img.src = url;
        } catch (error) {
            addLog(`Error cargando imagen: ${error.message}`, 'error');
        }
    }
    
    fitCanvasToImage() {
        if (!this.image) return;
        
        const maxWidth = window.innerWidth * 0.8;
        const maxHeight = 400;
        
        let width = this.image.width;
        let height = this.image.height;
        
        const ratio = width / height;
        
        if (width > maxWidth) {
            width = maxWidth;
            height = width / ratio;
        }
        if (height > maxHeight) {
            height = maxHeight;
            width = height * ratio;
        }
        
        this.scale = this.image.width / width;
        this.canvas.width = width;
        this.canvas.height = height;
    }
    
    handleClick(e) {
        const rect = this.canvas.getBoundingClientRect();
        const x = (e.clientX - rect.left) * this.scale;
        const y = (e.clientY - rect.top) * this.scale;
        
        this.points.push([x, y]);
        this.draw();
        updateROIDisplay();
        
        if (this.points.length >= 3) {
            elements.btnConfirmROI.disabled = false;
        }
    }
    
    draw() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        
        if (this.image) {
            this.ctx.drawImage(this.image, 0, 0, this.canvas.width, this.canvas.height);
        }
        
        if (this.points.length > 0) {
            // Dibujar polígono
            const scaledPoints = this.points.map(p => [
                p[0] / this.scale,
                p[1] / this.scale
            ]);
            
            this.ctx.strokeStyle = '#00ff00';
            this.ctx.fillStyle = 'rgba(0, 255, 0, 0.1)';
            this.ctx.lineWidth = 2;
            
            this.ctx.beginPath();
            this.ctx.moveTo(scaledPoints[0][0], scaledPoints[0][1]);
            for (let i = 1; i < scaledPoints.length; i++) {
                this.ctx.lineTo(scaledPoints[i][0], scaledPoints[i][1]);
            }
            if (this.points.length >= 3) {
                this.ctx.closePath();
            }
            this.ctx.stroke();
            this.ctx.fill();
            
            // Dibujar puntos
            scaledPoints.forEach((p, i) => {
                this.ctx.fillStyle = '#00ff00';
                this.ctx.beginPath();
                this.ctx.arc(p[0], p[1], 6, 0, Math.PI * 2);
                this.ctx.fill();
                
                this.ctx.fillStyle = '#ffffff';
                this.ctx.font = '14px Arial';
                this.ctx.fillText(i + 1, p[0] - 5, p[1] - 10);
            });
        }
    }
    
    reset() {
        this.points = [];
        this.draw();
        updateROIDisplay();
        elements.btnConfirmROI.disabled = true;
    }
}

const roiSelector = new ROISelector(elements.roiCanvas);

function updateROIDisplay() {
    elements.roiPointCount.textContent = `Puntos: ${roiSelector.points.length}/3+`;
}

elements.btnResetROI.addEventListener('click', () => {
    roiSelector.reset();
    addLog('Puntos de ROI eliminados', 'info');
});

elements.btnConfirmROI.addEventListener('click', () => {
    roiPoints = roiSelector.points;
    elements.roiSection.classList.add('hidden');
    addLog(`ROI confirmada con ${roiPoints.length} puntos`, 'success');
    processVideo();
});

elements.inputROI.addEventListener('change', async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    
    // Guardar archivo en servidor
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        elements.loadingSpinner.classList.remove('hidden');
        const response = await fetch(`${API_BASE}/upload-video`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) throw new Error('Error al subir video');
        
        const data = await response.json();
        const videoPath = data.filepath;
        
        roiPoints = [];
        roiSelector.points = [];
        elements.roiSection.classList.remove('hidden');
        
        await roiSelector.loadImage(videoPath);
        addLog(`Video cargado: ${file.name}`, 'success');
        
        elements.loadingSpinner.classList.add('hidden');
    } catch (error) {
        addLog(`Error: ${error.message}`, 'error');
        elements.loadingSpinner.classList.add('hidden');
    }
});

// ===================================
// WEBCAM
// ===================================
async function startWebcam() {
    try {
        elements.loadingSpinner.classList.remove('hidden');
        addLog('Inicializando webcam...', 'info');
        
        videoStream = await navigator.mediaDevices.getUserMedia({
            video: {
                width: { ideal: 1280 },
                height: { ideal: 720 }
            },
            audio: false
        });
        
        elements.videoElement.srcObject = videoStream;
        
        elements.videoElement.onloadedmetadata = () => {
            elements.loadingSpinner.classList.add('hidden');
            isRunning = true;
            elements.btnStart.disabled = true;
            elements.btnStop.disabled = false;
            startTime = Date.now();
            
            addLog('✓ Webcam iniciada correctamente', 'success');
            addLog('✓ Sistema de identificación facial: ACTIVO', 'success');
            addLog('✓ Cada persona será identificada por su rostro', 'info');
            
            captureFramesWebcam();
        };
        
    } catch (error) {
        addLog(`Error: ${error.message}`, 'error');
        elements.loadingSpinner.classList.add('hidden');
    }
}

async function captureFramesWebcam() {
    if (!isRunning) return;
    
    try {
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');
        
        canvas.width = elements.videoElement.videoWidth;
        canvas.height = elements.videoElement.videoHeight;
        
        ctx.drawImage(elements.videoElement, 0, 0);
        
        const imageData = canvas.toDataURL('image/jpeg', 0.7);
        
        const response = await fetch(`${API_BASE}/detect`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                image: imageData,
                confidence: parseFloat(elements.confidence.value),
                use_face_recognition: elements.useFaceRecognition.checked,
                mode: 'webcam'
            })
        });
        
        if (response.ok) {
            const result = await response.json();
            updateStats(result);
            drawDetections(result, elements.canvas);
            detectionData.push(result);
            
            frameCount++;
            if (frameCount % 30 === 0) {
                updateRuntime();
            }
        }
    } catch (error) {
        addLog(`Error de detección: ${error.message}`, 'error');
    }
    
    if (isRunning) {
        requestAnimationFrame(captureFramesWebcam);
    }
}

function stopWebcam() {
    isRunning = false;
    elements.btnStart.disabled = false;
    elements.btnStop.disabled = true;
    
    if (videoStream) {
        videoStream.getTracks().forEach(track => track.stop());
    }
    
    const elapsed = Math.floor((Date.now() - startTime) / 1000);
    addLog(`Captura detenida. Duración: ${elapsed}s`, 'warning');
    addLog(`Total contadas: ${detectionData.length || 0}`, 'info');
    
    if (detectionData.length > 0) {
        elements.btnDownloadCSV.disabled = false;
    }
}

// ===================================
// VIDEO PROCESSING
// ===================================
async function processVideo() {
    if (roiPoints.length < 3) {
        addLog('Debes definir mínimo 3 puntos para la ROI', 'error');
        return;
    }
    
    try {
        elements.loadingSpinner.classList.remove('hidden');
        isRunning = true;
        elements.btnStart.disabled = true;
        elements.btnStop.disabled = false;
        startTime = Date.now();
        detectionData = [];
        frameCount = 0;
        
        addLog('Procesando video con identificación facial...', 'info');
        
        // Obtener ruta del video procesado
        const videoPath = document.querySelector('input[type="file"]').files[0];
        if (!videoPath) {
            addLog('Debes cargar un video primero', 'error');
            return;
        }
        
        const response = await fetch(`${API_BASE}/process-video`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                confidence: parseFloat(elements.confidence.value),
                use_face_recognition: elements.useFaceRecognition.checked,
                roi_points: roiPoints
            })
        });
        
        if (!response.ok) throw new Error('Error procesando video');
        
        const result = await response.json();
        
        elements.loadingSpinner.classList.add('hidden');
        isRunning = false;
        elements.btnStart.disabled = false;
        elements.btnStop.disabled = true;
        
        updateStats(result);
        elements.btnDownloadCSV.disabled = false;
        
        addLog(`Video procesado: ${result.total_counted} personas contadas`, 'success');
        addLog(`Rostros identificados: ${result.face_count}`, 'success');
        
    } catch (error) {
        addLog(`Error: ${error.message}`, 'error');
        elements.loadingSpinner.classList.add('hidden');
    }
}

// ===================================
// BATCH PROCESSING
// ===================================
async function startBatchProcessing() {
    try {
        elements.loadingSpinner.classList.remove('hidden');
        elements.btnStart.disabled = true;
        elements.btnStop.disabled = false;
        isRunning = true;
        startTime = Date.now();
        detectionData = [];
        frameCount = 0;
        
        addLog('Iniciando procesamiento por lotes...', 'info');
        addLog('Capturando 300 frames de la webcam...', 'info');
        
        videoStream = await navigator.mediaDevices.getUserMedia({
            video: { width: { ideal: 1280 }, height: { ideal: 720 } }
        });
        
        elements.videoElement.srcObject = videoStream;
        
        elements.videoElement.onloadedmetadata = () => {
            elements.loadingSpinner.classList.add('hidden');
            captureBatchFrames();
        };
        
    } catch (error) {
        addLog(`Error: ${error.message}`, 'error');
        elements.loadingSpinner.classList.add('hidden');
    }
}

async function captureBatchFrames() {
    if (!isRunning || frameCount >= 300) {
        stopBatchProcessing();
        return;
    }
    
    try {
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');
        
        canvas.width = elements.videoElement.videoWidth;
        canvas.height = elements.videoElement.videoHeight;
        
        ctx.drawImage(elements.videoElement, 0, 0);
        
        const imageData = canvas.toDataURL('image/jpeg', 0.7);
        
        const response = await fetch(`${API_BASE}/detect`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                image: imageData,
                confidence: parseFloat(elements.confidence.value),
                use_face_recognition: elements.useFaceRecognition.checked,
                mode: 'batch'
            })
        });
        
        if (response.ok) {
            const result = await response.json();
            updateStats(result);
            detectionData.push(result);
            frameCount++;
            
            addLog(`Frame ${frameCount}/300 procesado`, 'info');
            updateRuntime();
        }
    } catch (error) {
        addLog(`Error: ${error.message}`, 'error');
    }
    
    if (isRunning && frameCount < 300) {
        setTimeout(captureBatchFrames, 50);
    }
}

function stopBatchProcessing() {
    isRunning = false;
    elements.btnStart.disabled = false;
    elements.btnStop.disabled = true;
    
    if (videoStream) {
        videoStream.getTracks().forEach(track => track.stop());
    }
    
    const elapsed = Math.floor((Date.now() - startTime) / 1000);
    addLog(`Procesamiento completado en ${elapsed}s`, 'success');
    addLog(`Total frames: ${frameCount}`, 'info');
    
    if (detectionData.length > 0) {
        elements.btnDownloadCSV.disabled = false;
    }
}

// ===================================
// DIBUJO DE DETECCIONES
// ===================================
function drawDetections(result, canvas) {
    canvas.width = elements.videoElement.videoWidth;
    canvas.height = elements.videoElement.videoHeight;
    
    const ctx = canvas.getContext('2d');
    ctx.drawImage(elements.videoElement, 0, 0);
    
    // Dibujar ROI
    if (result.roi_points && result.roi_points.length > 0) {
        ctx.fillStyle = 'rgba(0, 255, 0, 0.15)';
        ctx.strokeStyle = '#00ff00';
        ctx.lineWidth = 3;
        
        ctx.beginPath();
        ctx.moveTo(result.roi_points[0][0], result.roi_points[0][1]);
        for (let i = 1; i < result.roi_points.length; i++) {
            ctx.lineTo(result.roi_points[i][0], result.roi_points[i][1]);
        }
        ctx.closePath();
        ctx.stroke();
        ctx.fill();
    }
    
    // Dibujar detecciones
    if (result.detections) {
        result.detections.forEach(det => {
            const [x1, y1, x2, y2] = det.bbox;
            const color = det.face_id ? '#00ff00' : '#ffff00';
            
            // Bounding box
            ctx.strokeStyle = color;
            ctx.lineWidth = 2;
            ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);
            
            // Centro
            const cx = (x1 + x2) / 2;
            const cy = (y1 + y2) / 2;
            ctx.fillStyle = color;
            ctx.beginPath();
            ctx.arc(cx, cy, 8, 0, Math.PI * 2);
            ctx.fill();
            
            // Etiqueta
            const label = `ID:${det.unique_id} (${(det.confidence * 100).toFixed(0)}%)`;
            ctx.fillStyle = color;
            ctx.fillRect(x1, y1 - 25, label.length * 8 + 10, 25);
            ctx.fillStyle = '#ffffff';
            ctx.font = '14px Arial';
            ctx.fillText(label, x1 + 5, y1 - 5);
        });
    }
    
    // Panel de info
    ctx.fillStyle = 'rgba(0, 0, 0, 0.7)';
    ctx.fillRect(0, 0, canvas.width, 160);
    
    ctx.fillStyle = '#00ff00';
    ctx.font = 'bold 20px Arial';
    ctx.fillText('DETECTOR CON IDENTIFICACION FACIAL', 10, 30);
    
    ctx.fillStyle = '#ffffff';
    ctx.font = '16px Arial';
    ctx.fillText(`En zona: ${result.count_in_roi}`, 10, 60);
    ctx.fillText(`Total contadas: ${result.total_counted}`, 10, 90);
    ctx.fillText(`Rostros: ${result.face_count}`, 10, 120);
    ctx.fillText(`FPS: ${(result.fps || 0).toFixed(1)}`, 10, 150);
}

// ===================================
// CSV EXPORT
// ===================================
elements.btnDownloadCSV.addEventListener('click', () => {
    const filename = (elements.inputFilename.value || 'detecciones') + '.csv';
    
    if (detectionData.length === 0) {
        addLog('No hay datos para exportar', 'warning');
        return;
    }
    
    let csv = 'frame,total_counted,count_in_roi,face_count,fps\n';
    detectionData.forEach((data, idx) => {
        csv += `${idx},${data.total_counted},${data.count_in_roi},${data.face_count},${data.fps || 0}\n`;
    });
    
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    
    addLog(`CSV descargado: ${filename}`, 'success');
});

// ===================================
// EVENT LISTENERS
// ===================================
elements.btnStart.addEventListener('click', () => {
    if (currentMode === 'webcam') {
        startWebcam();
    } else if (currentMode === 'batch') {
        startBatchProcessing();
    } else if (currentMode === 'video') {
        if (roiPoints.length < 3) {
            addLog('Configura la ROI primero', 'error');
            elements.roiSection.classList.remove('hidden');
        }
    }
});

elements.btnStop.addEventListener('click', () => {
    isRunning = false;
    elements.btnStart.disabled = false;
    elements.btnStop.disabled = true;
    
    if (videoStream) {
        videoStream.getTracks().forEach(track => track.stop());
    }
    
    addLog('Operación detenida', 'warning');
});

// ===================================
// INICIALIZACIÓN
// ===================================
window.addEventListener('load', () => {
    addLog('Sistema listo - Selecciona un modo para comenzar', 'info');
    
    // Test de conexión al backend
    fetch(`${API_BASE}/health`)
        .then(r => r.json())
        .then(data => {
            if (data.status === 'ok') {
                addLog('✓ Conexión al backend establecida', 'success');
            }
        })
        .catch(err => {
            addLog(`⚠ Backend no disponible en ${API_BASE}`, 'warning');
            addLog('Asegúrate de ejecutar: python app_backend.py', 'warning');
        });
});

// Limpiar recursos al salir
window.addEventListener('beforeunload', () => {
    if (videoStream) {
        videoStream.getTracks().forEach(track => track.stop());
    }
});
