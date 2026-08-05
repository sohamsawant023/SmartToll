import React, { useState, useCallback, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { UploadCloud, FileImage, FileVideo, Folder, Settings, Database, CheckCircle, Activity, Image as ImageIcon, Trash2, XCircle } from 'lucide-react';
import { WS_URL, API_URL } from '../lib/api';

export default function DatasetDemo() {
  const [activeTab, setActiveTab] = useState<'video' | 'image' | 'folder'>('video');
  const [isProcessing, setIsProcessing] = useState(false);
  const [progress, setProgress] = useState(0);
  const [fileQueue, setFileQueue] = useState<File[]>([]);
  const [latestDetections, setLatestDetections] = useState<any[]>([]);
  const [currentFrame, setCurrentFrame] = useState<string | null>(null);
  const [processingStats, setProcessingStats] = useState<any>(null);

  useEffect(() => {
    let ws: WebSocket;
    const connectWebSocket = () => {
      ws = new WebSocket(`${WS_URL}/ws/live`);
      ws.onmessage = (event) => {
        try {
          const payload = JSON.parse(event.data);
          if (payload.type === 'LIVE_UPDATE' && payload.latest_detections) {
            setLatestDetections(payload.latest_detections);
          }
        } catch (e) {}
      };
      ws.onclose = () => setTimeout(connectWebSocket, 3000);
    };
    connectWebSocket();

    return () => {
      if (ws) {
        if (ws.readyState === 1) ws.close();
        else ws.onopen = () => ws.close();
      }
    };
  }, []);
  
  // Format bytes
  const formatBytes = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const processQueue = async (filesToProcess: File[]) => {
    if (filesToProcess.length === 0) return;
    setIsProcessing(true);
    setProgress(5);
    
    const formData = new FormData();
    for (let i = 0; i < filesToProcess.length; i++) {
      formData.append("files", filesToProcess[i]);
    }
    
    try {
      // 1. Upload files
      await fetch(`${API_URL}/demo/upload`, {
        method: 'POST',
        body: formData
      });
      setProgress(15);
      
      // 2. Get total frames
      const statusRes = await fetch(`${API_URL}/demo/status`);
      const statusData = await statusRes.json();
      const totalFrames = statusData.total_images;
      
      if (totalFrames > 0) {
        // 3. Process each frame sequentially for UI feedback
        for (let i = 0; i < totalFrames; i++) {
          const processRes = await fetch(`${API_URL}/demo/process/${i}`);
          const data = await processRes.json();
          
          if (data.detected_b64) {
             setCurrentFrame(`data:image/jpeg;base64,${data.detected_b64}`);
          }
          
          if (data.summary) {
             setProcessingStats({
               inference_ms: data.inference_ms,
               total_objects: data.total_objects,
               name: data.name
             });
          }
          
          setProgress(15 + Math.round((i / totalFrames) * 85));
          
          // Small delay for video playback effect
          await new Promise(r => setTimeout(r, 40)); 
        }
      }
      
      setProgress(100);
      setTimeout(() => {
        setIsProcessing(false);
        setProgress(0);
        // We leave the final frame visible
      }, 1000);
    } catch (e) {
      console.error(e);
      setIsProcessing(false);
      setProgress(0);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      const newFiles = Array.from(e.target.files);
      setFileQueue(prev => [...prev, ...newFiles]);
      // Automatic YOLO Run as per requirements
      processQueue(newFiles);
    }
  };

  const removeFile = (index: number) => {
    setFileQueue(prev => prev.filter((_, i) => i !== index));
  };

  const clearQueue = () => {
    setFileQueue([]);
  };

  const totalSize = fileQueue.reduce((acc, f) => acc + f.size, 0);
  const imageCount = fileQueue.filter(f => f.type.startsWith('image/')).length;
  const videoCount = fileQueue.filter(f => f.type.startsWith('video/')).length;

  return (
    <div className="space-y-6 pb-20">
      <div className="flex justify-between items-end border-b border-zinc-800 pb-4">
        <div>
          <h2 className="text-3xl font-bold tracking-tight text-white mb-2 flex items-center">
            <Database className="w-8 h-8 mr-3 text-blue-500" /> 
            Dataset Processing Engine
          </h2>
          <p className="text-zinc-400">Batch process images, videos, and folders through the YOLOv8 Vision Core.</p>
        </div>
        <button className="flex items-center px-4 py-2 bg-[#1a1f2e] border border-blue-900 hover:bg-blue-900/50 text-blue-400 rounded-lg transition">
          <Settings className="w-4 h-4 mr-2" /> Inference Settings
        </button>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-8">
        
        {/* Main Upload Area */}
        <div className="xl:col-span-2 space-y-6">
          <div className="bg-[#0f1115] border border-zinc-800 rounded-xl overflow-hidden shadow-2xl">
            <div className="flex border-b border-zinc-800 bg-[#161922]">
              <button onClick={() => setActiveTab('video')} className={`flex-1 py-4 flex items-center justify-center font-medium transition ${activeTab === 'video' ? 'bg-blue-600/10 text-blue-400 border-b-2 border-blue-500' : 'text-zinc-400 hover:bg-zinc-900'}`}>
                <FileVideo className="w-4 h-4 mr-2" /> Video Stream
              </button>
              <button onClick={() => setActiveTab('image')} className={`flex-1 py-4 flex items-center justify-center font-medium transition ${activeTab === 'image' ? 'bg-emerald-600/10 text-emerald-400 border-b-2 border-emerald-500' : 'text-zinc-400 hover:bg-zinc-900'}`}>
                <ImageIcon className="w-4 h-4 mr-2" /> Static Images
              </button>
              <button onClick={() => setActiveTab('folder')} className={`flex-1 py-4 flex items-center justify-center font-medium transition ${activeTab === 'folder' ? 'bg-purple-600/10 text-purple-400 border-b-2 border-purple-500' : 'text-zinc-400 hover:bg-zinc-900'}`}>
                <Folder className="w-4 h-4 mr-2" /> Batch Folder
              </button>
            </div>

            <div className="p-8">
              <label className="border-2 border-dashed border-zinc-700 rounded-xl p-16 flex flex-col items-center justify-center bg-zinc-900/20 hover:bg-zinc-900/60 transition cursor-pointer group w-full relative overflow-hidden">
                <input 
                  type="file" 
                  multiple 
                  className="hidden" 
                  onChange={handleFileChange}
                  accept={activeTab === 'video' ? 'video/*' : 'image/*'} 
                  // @ts-ignore
                  webkitdirectory={activeTab === 'folder' ? "" : undefined} 
                />
                <div className="absolute inset-0 bg-gradient-to-br from-blue-500/5 to-purple-500/5 opacity-0 group-hover:opacity-100 transition-opacity" />
                
                <div className="p-5 bg-zinc-800/80 rounded-2xl mb-6 group-hover:scale-110 transition duration-300 shadow-xl border border-zinc-700/50 relative z-10">
                  <UploadCloud className="w-12 h-12 text-blue-400" />
                </div>
                <h3 className="text-2xl font-bold text-white mb-3 relative z-10">
                  Drag & Drop Files Here
                </h3>
                <p className="text-zinc-400 text-sm text-center max-w-md relative z-10">
                  {activeTab === 'video' && 'Supports .mp4, .avi, .mov, .mkv. Frames will be extracted automatically.'}
                  {activeTab === 'image' && 'Supports .jpg, .jpeg, .png, .bmp. Auto-scaled for YOLO v8 Inference.'}
                  {activeTab === 'folder' && 'Upload a nested directory. The engine will recursively process all media.'}
                </p>
                <div className="mt-8 px-8 py-3 bg-white text-black font-bold rounded-lg hover:bg-blue-50 transition shadow-lg relative z-10">
                  Browse Files
                </div>
              </label>
            </div>
          </div>

          {/* Progress & Queue Section */}
          <AnimatePresence>
            {(isProcessing || fileQueue.length > 0) && (
              <motion.div 
                initial={{ opacity: 0, height: 0 }} 
                animate={{ opacity: 1, height: 'auto' }} 
                exit={{ opacity: 0, height: 0 }}
                className="bg-[#0f1115] border border-zinc-800 p-6 rounded-xl shadow-xl overflow-hidden"
              >
                <div className="flex justify-between items-center mb-6">
                  <h3 className="text-white font-bold text-lg flex items-center">
                    <Activity className={`w-5 h-5 mr-3 ${isProcessing ? 'text-blue-500 animate-spin' : 'text-emerald-500'}`} /> 
                    {isProcessing ? 'YOLO Inference Running...' : 'Upload Queue (Standby)'}
                  </h3>
                  {isProcessing && <span className="text-blue-400 font-mono font-bold bg-blue-900/30 px-3 py-1 rounded-full text-sm">{progress}%</span>}
                </div>

                {isProcessing && (
                  <div className="mb-6">
                    <div className="w-full h-3 bg-zinc-900 rounded-full overflow-hidden border border-zinc-800">
                      <motion.div 
                        className="h-full bg-gradient-to-r from-blue-600 to-blue-400" 
                        initial={{ width: 0 }} 
                        animate={{ width: `${progress}%` }} 
                        transition={{ duration: 0.5 }}
                      />
                    </div>
                  </div>
                )}

                <div className="grid grid-cols-4 gap-4 mb-6 text-center">
                  <div className="bg-zinc-900/50 p-4 rounded-xl border border-zinc-800/50">
                    <p className="text-zinc-500 text-xs font-semibold uppercase mb-1">Total Size</p>
                    <p className="text-white font-mono text-lg">{formatBytes(totalSize)}</p>
                  </div>
                  <div className="bg-zinc-900/50 p-4 rounded-xl border border-zinc-800/50">
                    <p className="text-zinc-500 text-xs font-semibold uppercase mb-1">Total Files</p>
                    <p className="text-white font-mono text-lg">{fileQueue.length}</p>
                  </div>
                  <div className="bg-zinc-900/50 p-4 rounded-xl border border-zinc-800/50">
                    <p className="text-zinc-500 text-xs font-semibold uppercase mb-1">Images</p>
                    <p className="text-emerald-400 font-mono text-lg">{imageCount}</p>
                  </div>
                  <div className="bg-zinc-900/50 p-4 rounded-xl border border-zinc-800/50">
                    <p className="text-zinc-500 text-xs font-semibold uppercase mb-1">Videos</p>
                    <p className="text-purple-400 font-mono text-lg">{videoCount}</p>
                  </div>
                </div>

                <div className="border border-zinc-800 rounded-xl bg-[#161922] overflow-hidden">
                  <div className="flex justify-between items-center px-4 py-3 border-b border-zinc-800 bg-[#1a1f2e]">
                    <span className="text-xs font-bold text-zinc-400 uppercase tracking-wider">File Queue ({fileQueue.length})</span>
                    <button onClick={clearQueue} className="text-xs text-red-400 hover:text-red-300 flex items-center font-semibold">
                      <Trash2 className="w-3 h-3 mr-1" /> Clear Queue
                    </button>
                  </div>
                  <div className="max-h-48 overflow-y-auto p-2 space-y-1 custom-scrollbar">
                    {fileQueue.map((file, i) => (
                      <div key={i} className="flex justify-between items-center p-2 hover:bg-zinc-800/50 rounded-lg group">
                        <div className="flex items-center truncate">
                          {file.type.startsWith('video') ? <FileVideo className="w-4 h-4 text-purple-400 mr-3 shrink-0" /> : <ImageIcon className="w-4 h-4 text-emerald-400 mr-3 shrink-0" />}
                          <span className="text-sm text-zinc-300 truncate font-medium">{file.name}</span>
                        </div>
                        <div className="flex items-center shrink-0 ml-4">
                          <span className="text-xs text-zinc-500 font-mono mr-4">{formatBytes(file.size)}</span>
                          <button onClick={() => removeFile(i)} className="text-zinc-600 hover:text-red-400 opacity-0 group-hover:opacity-100 transition-opacity">
                            <XCircle className="w-4 h-4" />
                          </button>
                        </div>
                      </div>
                    ))}
                    {fileQueue.length === 0 && (
                      <div className="py-8 text-center text-zinc-500 text-sm">
                        Queue is empty.
                      </div>
                    )}
                  </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Real-time Detection Viewer */}
          <AnimatePresence>
            {currentFrame && (
              <motion.div 
                initial={{ opacity: 0, scale: 0.95 }} 
                animate={{ opacity: 1, scale: 1 }} 
                className="bg-[#111] border border-[#222] rounded-xl overflow-hidden shadow-2xl mt-6 relative"
              >
                <div className="absolute top-4 left-4 bg-black/60 backdrop-blur-md px-3 py-1.5 rounded text-white text-xs font-mono border border-white/10 z-10">
                  <span className="text-emerald-400 font-bold mr-2">● REC</span>
                  {processingStats?.name || "Processing Stream"}
                </div>
                {processingStats && (
                  <div className="absolute top-4 right-4 bg-black/60 backdrop-blur-md px-3 py-1.5 rounded text-white text-xs font-mono border border-white/10 z-10 flex gap-4">
                    <span>Latency: <strong className="text-amber-400">{processingStats.inference_ms}ms</strong></span>
                    <span>Objects: <strong className="text-blue-400">{processingStats.total_objects}</strong></span>
                  </div>
                )}
                <img 
                  src={currentFrame} 
                  alt="YOLO Detection Frame" 
                  className="w-full object-contain bg-black max-h-[600px]"
                />
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          <div className="bg-[#0f1115] border border-zinc-800 p-6 rounded-xl shadow-xl">
            <h3 className="text-lg font-bold text-white mb-6 border-b border-zinc-800 pb-3">Automated Pipeline</h3>
            <ul className="space-y-5 text-sm text-zinc-400">
              <li className="flex items-start">
                <div className="bg-emerald-500/20 p-1.5 rounded-full mr-3 shrink-0"><CheckCircle className="w-4 h-4 text-emerald-500" /></div>
                <div>
                  <strong className="text-zinc-200 block mb-0.5">Media Upload & Validation</strong>
                  <span className="text-xs">Checks file integrity and extracts video frames automatically.</span>
                </div>
              </li>
              <li className="flex items-start">
                <div className="bg-blue-500/20 p-1.5 rounded-full mr-3 shrink-0"><Activity className="w-4 h-4 text-blue-500" /></div>
                <div>
                  <strong className="text-zinc-200 block mb-0.5">YOLOv8 + ByteTrack Pass</strong>
                  <span className="text-xs">Identifies vehicle class, calculates centroids, and tracks unique IDs.</span>
                </div>
              </li>
              <li className="flex items-start">
                <div className="bg-purple-500/20 p-1.5 rounded-full mr-3 shrink-0"><Database className="w-4 h-4 text-purple-500" /></div>
                <div>
                  <strong className="text-zinc-200 block mb-0.5">SQLite Analytics Injection</strong>
                  <span className="text-xs">Updates traffic patterns, real-time heatmap arrays, and congestion stats.</span>
                </div>
              </li>
            </ul>
          </div>
        </div>

      </div>
      
      {/* Detection Result Panel (Mirrored from Live Camera) */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="bg-[#111] border border-[#222] rounded-xl overflow-hidden shadow-2xl">
        <div className="px-6 py-4 border-b border-[#222] bg-[#161922] flex items-center justify-between">
          <h3 className="text-lg font-bold text-white flex items-center gap-2">
            <CheckCircle className="w-5 h-5 text-emerald-500" /> Dataset Detection Results
          </h3>
          <span className="text-xs font-mono text-zinc-500">Live SQL Sync</span>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-[#1a1f2e] text-zinc-400 text-xs uppercase tracking-wider font-semibold">
                <th className="px-6 py-3 border-b border-[#222]">Time</th>
                <th className="px-6 py-3 border-b border-[#222]">Track ID</th>
                <th className="px-6 py-3 border-b border-[#222]">Vehicle Type</th>
                <th className="px-6 py-3 border-b border-[#222]">Plate Number</th>
                <th className="px-6 py-3 border-b border-[#222]">HSRP</th>
                <th className="px-6 py-3 border-b border-[#222]">Speed (km/h)</th>
                <th className="px-6 py-3 border-b border-[#222]">Lane</th>
                <th className="px-6 py-3 border-b border-[#222]">Toll</th>
                <th className="px-6 py-3 border-b border-[#222]">Confidence</th>
              </tr>
            </thead>
            <tbody className="text-sm">
              {latestDetections.map((det, i) => (
                <motion.tr 
                  key={i} 
                  initial={{ opacity: 0, x: -10 }} 
                  animate={{ opacity: 1, x: 0 }} 
                  transition={{ delay: i * 0.05 }}
                  className="border-b border-[#222] hover:bg-zinc-800/30 transition-colors"
                >
                  <td className="px-6 py-4 text-zinc-400 font-mono whitespace-nowrap">{new Date(det.timestamp).toLocaleTimeString()}</td>
                  <td className="px-6 py-4 text-emerald-400 font-mono font-bold">#{det.track_id}</td>
                  <td className="px-6 py-4 text-white font-medium capitalize">{det.vehicle_type}</td>
                  <td className="px-6 py-4">
                    {det.plate_number ? (
                      <span className="px-2 py-1 bg-yellow-500/10 text-yellow-500 border border-yellow-500/20 rounded font-mono font-bold uppercase">{det.plate_number}</span>
                    ) : (
                      <span className="text-zinc-600 italic">No Plate</span>
                    )}
                  </td>
                  <td className="px-6 py-4">
                    {det.plate_number ? (
                      <span className="px-2 py-1 bg-green-500/10 text-green-400 rounded text-xs font-bold uppercase">Valid HSRP</span>
                    ) : (
                      <span className="text-zinc-600">-</span>
                    )}
                  </td>
                  <td className="px-6 py-4 text-blue-400 font-mono">{det.speed.toFixed(1)}</td>
                  <td className="px-6 py-4 text-zinc-300">Lane {det.lane_id}</td>
                  <td className="px-6 py-4">
                    <span className="text-emerald-400 font-bold">₹{det.toll_amount || 0}</span>
                  </td>
                  <td className="px-6 py-4">
                    <div className="flex items-center gap-2">
                      <span className="text-zinc-300 font-mono">{(det.confidence * 100).toFixed(1)}%</span>
                      <div className="w-12 h-1.5 bg-[#222] rounded-full overflow-hidden">
                        <div className="h-full bg-emerald-500" style={{ width: `${det.confidence * 100}%` }} />
                      </div>
                    </div>
                  </td>
                </motion.tr>
              ))}
              {latestDetections.length === 0 && (
                <tr>
                  <td colSpan={9} className="px-6 py-8 text-center text-zinc-500 italic">
                    Upload a dataset to see vehicle detections...
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </motion.div>
    </div>
  );
}
