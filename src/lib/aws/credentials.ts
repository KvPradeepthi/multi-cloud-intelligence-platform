// AWS Credentials Management
// Stores credentials in sessionStorage by default (with optional localStorage persistence)
// for browser-based access while limiting exposure across browser restarts.

export interface AWSCredentials {
    accessKeyId: string;
    secretAccessKey: string;
    region: string;
}

const CREDENTIALS_KEY = 'mcip_aws_credentials';
const LEGACY_CREDENTIALS_KEY = 'consolesensei_aws_credentials';

/**
 * Save AWS credentials to sessionStorage (or localStorage when remember=true)
 */
export function saveCredentials(credentials: AWSCredentials, remember = false): void {
    const serialized = JSON.stringify(credentials);
    if (remember) {
        localStorage.setItem(CREDENTIALS_KEY, serialized);
        sessionStorage.removeItem(CREDENTIALS_KEY);
    } else {
        sessionStorage.setItem(CREDENTIALS_KEY, serialized);
        localStorage.removeItem(CREDENTIALS_KEY);
    }
    localStorage.removeItem(LEGACY_CREDENTIALS_KEY);
}

/**
 * Get AWS credentials from sessionStorage or localStorage
 */
export function getCredentials(): AWSCredentials | null {
    const stored =
        sessionStorage.getItem(CREDENTIALS_KEY) ||
        localStorage.getItem(CREDENTIALS_KEY) ||
        localStorage.getItem(LEGACY_CREDENTIALS_KEY);
    if (!stored) return null;

    try {
        return JSON.parse(stored) as AWSCredentials;
    } catch {
        return null;
    }
}

/**
 * Clear AWS credentials from all browser storage
 */
export function clearCredentials(): void {
    sessionStorage.removeItem(CREDENTIALS_KEY);
    localStorage.removeItem(CREDENTIALS_KEY);
    localStorage.removeItem(LEGACY_CREDENTIALS_KEY);
}

/**
 * Check if AWS credentials are configured
 */
export function hasCredentials(): boolean {
    return getCredentials() !== null;
}

/**
 * Get default region or from credentials
 */
export function getRegion(): string {
    const creds = getCredentials();
    return creds?.region || 'us-east-1';
}
