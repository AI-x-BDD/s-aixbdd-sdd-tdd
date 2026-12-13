// 在輸出邊界旁接分析器，不取代瀏覽器的合成與播放。
export function listen() {
  window.notes = []
  window.outputPeak = 0
  const connect = AudioNode.prototype.connect
  AudioNode.prototype.connect = function (destination, ...args) {
    if (destination === this.context.destination) {
      const analyser = this.context.createAnalyser()
      analyser.fftSize = 8192
      connect.call(this, analyser)
      const samples = new Float32Array(analyser.fftSize)
      const scan = () => {
        analyser.getFloatTimeDomainData(samples)
        for (const sample of samples) window.outputPeak = Math.max(window.outputPeak, Math.abs(sample))
      }
      const timer = setInterval(scan, 20)
      setTimeout(() => clearInterval(timer), 800)
    }
    return connect.call(this, destination, ...args)
  }
  const start = AudioBufferSourceNode.prototype.start
  AudioBufferSourceNode.prototype.start = function (...args) {
    const samples = this.buffer.getChannelData(0)
    const rate = this.buffer.sampleRate
    let peak = 0
    let crossings = 0
    for (let i = 0; i < samples.length; i++) {
      peak = Math.max(peak, Math.abs(samples[i]))
      if (i < rate * .05 && samples[i - 1] < 0 && samples[i] >= 0) crossings++
    }
    window.notes.push({ time: performance.now(), duration: this.buffer.duration, peak, crossings })
    return start.apply(this, args)
  }
}
