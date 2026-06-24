// 환경별 설정 (VITE_ENV=dev 이면 개발망, 그 외 운영)
const ENV = import.meta.env.VITE_ENV || 'prod'

export const IS_DEV = ENV === 'dev'
const CONFIGS = {
  prod: {
    cognito: { region: 'ap-northeast-2', userPoolId: 'ap-northeast-2_REDACTED', clientId: 'REDACTED_CLIENT_ID' },
    apiBaseUrl: 'https://REDACTED_APIID.execute-api.ap-northeast-2.amazonaws.com/prod',
  },
  dev: {
    cognito: { region: 'ap-northeast-2', userPoolId: 'ap-northeast-2_REDACTED', clientId: 'REDACTED_CLIENT_ID' },
    apiBaseUrl: 'https://REDACTED_APIID.execute-api.ap-northeast-2.amazonaws.com/prod',
  },
}

const current = CONFIGS[ENV] || CONFIGS.prod

export const COGNITO_CONFIG = current.cognito

export const API_CONFIG = {
  baseUrl: current.apiBaseUrl,
  endpoints: {
    listAccounts: '/list-accounts',
    startAudit: '/start-audit',
    startAuditFargate: '/start-audit-fargate',
    checkStatus: '/check-status',
    getResults: '/get-results',
    myJobs: '/my-jobs',
    terminateScan: '/terminate-scan',
    deleteJob: '/delete-job',
    manageUsers: '/manage-users',
    schedules: '/schedules',
    scanSummary: '/scan-summary',
    scanCompare: '/scan-compare',
    exceptions: '/exceptions',
    requests: '/requests',
  },
}

export const FRAMEWORKS = [
  { value: '', label: '프레임워크를 선택하세요...' },
  { value: 'kisa_isms_p_2023_korean_aws', label: 'KISA ISMS-P 2023' },
  { value: 'kisa_isms_p_2023_korean_aws_custom', label: 'Saltware SCR 프레임워크 (KISA ISMS-P 2023)' },
  { value: 'cis_2.0_aws', label: 'CIS AWS 2.0' },
  { value: 'aws_foundational_security_best_practices_aws', label: 'AWS Foundational Security' },
  { value: 'aws_well_architected_framework_security_pillar_aws', label: 'AWS Well-Architected (Security)' },
]

export const FRAMEWORK_MAP = {
  'kisa_isms_p_2023_korean_aws': 'KISA ISMS-P 2023',
  'kisa_isms_p_2023_korean_aws_custom': 'Saltware SCR 프레임워크 (KISA ISMS-P 2023)',
  'kisa_isms_p_2023_aws': 'KISA ISMS-P 2023',
  'cis_2.0_aws': 'CIS AWS Foundations Benchmark v2.0',
  'aws_foundational_security_best_practices_aws': 'AWS Foundational Security Best Practices',
  'aws_well_architected_framework_security_pillar_aws': 'AWS Well-Architected Framework - Security Pillar',
}

export function getFrameworkDisplayName(id) {
  return FRAMEWORK_MAP[id] || id
}
