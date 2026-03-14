'use client';

import { useState, useCallback } from 'react';
import { Upload, FileVideo, Loader2, Copy, Check, Download, AlertCircle, Image as ImageIcon, Video } from 'lucide-react';

interface Shot {
  shot_id: number;
  time_range: string;
  nanobanan_prompt: string;
  veo_prompt: string;
}

interface AnalysisResult {
  video_concept: string;
  shots: Shot[];
}

export default function DashboardPage() {
  const [file, setFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [credits, setCredits] = useState(3);
  const [dragActive, setDragActive] = useState(false);

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile?.type.startsWith('video/')) {
      setFile(droppedFile);
      setError(null);
    } else {
      setError('Please upload a valid video file format (mp4, webm).');
    }
  }, []);

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      setFile(selectedFile);
      setError(null);
    }
  };

  const analyzeVideo = async () => {
    if (!file) return;
    
    if (credits < 1) {
      setError('No credits remaining. Please purchase more credits.');
      return;
    }

    setIsUploading(true);
    setIsAnalyzing(false);
    setError(null);
    setResult(null);

    try {
      const formData = new FormData();
      formData.append('video', file);

      // Start upload
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || '';
      const response = await fetch(`${apiUrl}/api/videos/analyze`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${localStorage.getItem('token')}`,
        },
        body: formData,
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || 'Upload failed');
      }

      const { job_id } = await response.json();
      setIsUploading(false);
      setIsAnalyzing(true);

      // Poll for result
      let attempts = 0;
      const maxAttempts = 120;

      while (attempts < maxAttempts) {
        await new Promise((r) => setTimeout(r, 3000));
        
        const apiUrl = process.env.NEXT_PUBLIC_API_URL || '';
        const statusRes = await fetch(`${apiUrl}/api/videos/jobs/${job_id}`, {
          headers: {
            Authorization: `Bearer ${localStorage.getItem('token')}`,
          },
        });
        
        const status = await statusRes.json();
        
        if (status.status === 'completed' && status.result) {
          setResult(status.result);
          setCredits((c) => c - 1);
          break;
        } else if (status.status === 'failed') {
          throw new Error(status.message || 'Analysis failed');
        }
        
        attempts++;
      }

      if (attempts >= maxAttempts) {
        throw new Error('Analysis timed out. Please try again.');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Something went wrong');
    } finally {
      setIsUploading(false);
      setIsAnalyzing(false);
    }
  };

  const copyToClipboard = (text: string, id: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const downloadJSON = () => {
    if (!result) return;
    const blob = new Blob([JSON.stringify(result, null, 2)], {
      type: 'application/json',
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'video-prompts.json';
    a.click();
  };

  return (
    <div className="min-h-screen bg-gray-50 py-12">
      <div className="mx-auto max-w-5xl px-4">
        {/* Header */}
        <div className="mb-8 flex items-center justify-between bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
          <div>
            <h1 className="text-3xl font-extrabold text-gray-900 tracking-tight">Video Analysis</h1>
            <p className="text-gray-500 mt-1">Extract powerful prompts from any video footage.</p>
          </div>
          <div className="flex items-center gap-4 bg-gray-50 px-4 py-2 rounded-xl">
            <div className="flex flex-col">
              <span className="text-xs text-gray-500 font-medium uppercase tracking-wider">Credits</span>
              <strong className="text-xl text-primary-600">{credits}</strong>
            </div>
            <a
              href="/pricing"
              className="ml-4 rounded-lg bg-primary-600 px-4 py-2 text-sm font-semibold text-white hover:bg-primary-500 transition-colors shadow-sm"
            >
              Get More
            </a>
          </div>
        </div>

        {error && (
            <div className="mb-8 flex items-center gap-2 p-4 text-red-700 bg-red-50 border border-red-200 rounded-xl">
               <AlertCircle className="w-5 h-5" />
               <p className="font-medium">{error}</p>
            </div>
        )}

        {/* Upload Area */}
        {!result && !isAnalyzing && (
          <div 
             className={`relative mt-8 rounded-3xl border-2 border-dashed p-16 text-center transition-all ${dragActive ? 'border-primary-500 bg-primary-50 scale-[1.01]' : 'border-gray-300 bg-white hover:border-gray-400'}`}
             onDragEnter={handleDrag}
             onDragLeave={handleDrag}
             onDragOver={handleDrag}
             onDrop={handleDrop}
          >
            {isUploading ? (
              <div className="flex flex-col items-center gap-4">
                <Loader2 className="h-12 w-12 animate-spin text-primary-600" />
                <p className="text-xl font-medium text-gray-700">Uploading your video...</p>
                <p className="text-gray-500">This might take a moment depending on the size.</p>
              </div>
            ) : (
              <div className="flex flex-col items-center">
                <div className="rounded-full bg-primary-100 p-4 mb-6 shadow-inner">
                    <Upload className="h-10 w-10 text-primary-600" />
                </div>
                <h3 className="mt-4 text-2xl font-bold text-gray-900">
                  Upload your video
                </h3>
                <p className="mt-2 mb-8 text-gray-500 max-w-md">
                  Drag and drop your video file here, or click to browse. Max size 500MB (MP4, WEBM).
                </p>
                
                {file ? (
                  <div className="flex flex-col items-center gap-4">
                    <div className="flex items-center gap-3 rounded-full bg-gray-100 px-6 py-3 font-medium text-gray-700 border border-gray-200 shadow-sm">
                      <FileVideo className="h-5 w-5 text-primary-500" />
                      {file.name}
                    </div>
                    <button
                      onClick={analyzeVideo}
                      className="mt-4 rounded-full bg-primary-600 px-10 py-4 text-lg font-bold text-white shadow-lg hover:bg-primary-500 hover:shadow-primary-500/30 transition-all hover:-translate-y-1"
                    >
                      Extract Prompts (Cost: 1 Credit)
                    </button>
                  </div>
                ) : (
                  <div>
                    <label className="cursor-pointer rounded-full bg-gray-900 px-8 py-4 text-base font-semibold text-white shadow-md hover:bg-gray-800 transition-all">
                      Browse Files
                      <input
                        type="file"
                        className="hidden"
                        accept="video/*"
                        onChange={handleFileSelect}
                      />
                    </label>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* Loading State */}
        {isAnalyzing && (
          <div className="mt-8 rounded-3xl bg-white p-16 text-center shadow-sm border border-gray-100">
            <div className="flex flex-col items-center gap-6">
                <div className="relative">
                    <div className="absolute inset-0 rounded-full blur-xl bg-primary-400 opacity-20 animate-pulse"></div>
                    <Loader2 className="relative h-16 w-16 animate-spin text-primary-600" />
                </div>
              <div>
                <h3 className="text-2xl font-bold text-gray-900 animate-pulse">Vision AI is Extracting Prompts...</h3>
                <p className="text-gray-500 mt-2">Analyzing scene structures, physics, and lighting. This can take up to 2 minutes.</p>
              </div>
            </div>
          </div>
        )}

        {/* Results */}
        {result && (
          <div className="mt-8 space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-500">
            <div className="flex items-center justify-between rounded-2xl bg-white p-8 shadow-sm border border-gray-100">
              <div>
                <h2 className="text-2xl font-bold text-gray-900">Overall Video Concept</h2>
                <p className="mt-3 text-lg text-gray-600 leading-relaxed max-w-3xl">{result.video_concept}</p>
              </div>
              <button
                onClick={downloadJSON}
                className="flex items-center gap-2 rounded-xl bg-gray-100 px-5 py-3 font-semibold text-gray-700 hover:bg-gray-200 transition-colors border border-gray-200"
              >
                <Download className="h-5 w-5" />
                Export JSON
              </button>
            </div>

            <div className="grid gap-8">
              {result.shots.map((shot, index) => (
                <div key={shot.shot_id} className="rounded-3xl bg-white p-8 shadow-sm border border-gray-100 overflow-hidden relative">
                  
                  <div className="absolute top-0 right-0 bg-gray-50 px-4 py-2 rounded-bl-2xl border-l border-b border-gray-100 font-mono text-sm text-gray-500 font-bold">
                    Scene {index + 1}
                  </div>
                  
                  <div className="flex items-center gap-4 mb-6">
                     <div className="h-10 w-10 bg-primary-100 text-primary-700 rounded-full flex items-center justify-center font-bold">{index + 1}</div>
                     <span className="rounded-full bg-gray-100 px-4 py-1.5 text-sm font-semibold text-gray-700 font-mono border border-gray-200">
                       {shot.time_range}
                     </span>
                  </div>
                  
                  <div className="grid gap-8 md:grid-cols-2">
                    {/* Image Prompt */}
                    <div className="rounded-2xl border border-gray-100 bg-gray-50/50 p-6">
                      <div className="mb-4 flex items-center justify-between">
                        <div className="flex items-center gap-2 text-primary-700 font-semibold">
                            <ImageIcon className="w-5 h-5"/>
                            <h4 className="text-lg">Static Image Generation</h4>
                        </div>
                        <button
                          onClick={() => copyToClipboard(shot.nanobanan_prompt, `nano-${shot.shot_id}`)}
                          className="p-2 text-gray-400 hover:text-gray-700 bg-white rounded-lg shadow-sm border border-gray-200 transition-colors"
                          title="Copy prompt"
                        >
                          {copiedId === `nano-${shot.shot_id}` ? (
                            <Check className="h-4 w-4 text-green-600" />
                          ) : (
                            <Copy className="h-4 w-4" />
                          )}
                        </button>
                      </div>
                      <p className="text-gray-800 font-mono text-sm leading-relaxed bg-white p-4 rounded-xl shadow-sm border border-gray-100">
                        {shot.nanobanan_prompt}
                      </p>
                    </div>

                    {/* VEO Prompt */}
                    <div className="rounded-2xl border border-gray-100 bg-gray-50/50 p-6">
                      <div className="mb-4 flex items-center justify-between">
                        <div className="flex items-center gap-2 text-primary-700 font-semibold">
                           <Video className="w-5 h-5"/>
                           <h4 className="text-lg">Dynamic Motion Prompt</h4>
                        </div>
                        <button
                          onClick={() => copyToClipboard(shot.veo_prompt, `veo-${shot.shot_id}`)}
                          className="p-2 text-gray-400 hover:text-gray-700 bg-white rounded-lg shadow-sm border border-gray-200 transition-colors"
                          title="Copy prompt"
                        >
                          {copiedId === `veo-${shot.shot_id}` ? (
                            <Check className="h-4 w-4 text-green-600" />
                          ) : (
                            <Copy className="h-4 w-4" />
                          )}
                        </button>
                      </div>
                      <p className="text-gray-800 font-mono text-sm leading-relaxed bg-white p-4 rounded-xl shadow-sm border border-gray-100">
                        {shot.veo_prompt}
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
            
            <div className="flex justify-center mt-12">
                <button
                onClick={() => { setFile(null); setResult(null); }}
                className="px-8 py-4 rounded-full text-gray-700 font-semibold bg-white border border-gray-200 shadow-sm hover:bg-gray-50 transition-all"
                >
                    Extract Another Video
                </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}