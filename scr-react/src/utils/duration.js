// 작업 소요 시간 계산/포맷팅 유틸
// startTime → 마지막 timestamp(또는 현재 시각) 차이를 한국어로 표현

export function formatDuration(startTime, endTime) {
  if (!startTime) return '-'
  const start = new Date(startTime)
  if (Number.isNaN(start.getTime())) return '-'
  const end = endTime ? new Date(endTime) : new Date()
  if (Number.isNaN(end.getTime())) return '-'

  const ms = end.getTime() - start.getTime()
  if (ms < 0) return '-'

  const totalSec = Math.floor(ms / 1000)
  const h = Math.floor(totalSec / 3600)
  const m = Math.floor((totalSec % 3600) / 60)
  const s = totalSec % 60

  if (h > 0) return `${h}시간 ${m}분 ${s}초`
  if (m > 0) return `${m}분 ${s}초`
  return `${s}초`
}

// 작업 종료 여부 판단 (소요 시간 계산용 endTime 결정에 사용)
export function isJobFinished(status) {
  return status === 'COMPLETED' || status === 'FAILED' || status === 'Terminated' || status === 'TERMINATED'
}

// 바이트 크기를 사람이 읽기 쉬운 단위로 변환 (예: 1536 → "1.5 KB")
export function formatBytes(bytes) {
  if (bytes == null || Number.isNaN(Number(bytes))) return ''
  const n = Number(bytes)
  if (n <= 0) return '0 B'
  const units = ['B', 'KB', 'MB', 'GB', 'TB']
  const i = Math.min(Math.floor(Math.log(n) / Math.log(1024)), units.length - 1)
  const val = n / Math.pow(1024, i)
  // B 단위는 소수점 없이, 그 외는 소수점 1자리
  return `${i === 0 ? val : val.toFixed(1)} ${units[i]}`
}
