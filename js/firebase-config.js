/**
 * Firebase Configuration for VaultDrop
 * =====================================
 * The public web-app config below is the default for this deployment.
 * A browser localStorage override can still be set through the Firebase Setup modal.
 */

export const DEFAULT_FIREBASE_CONFIG = {
  apiKey: 'AIzaSyCctZV2w1_fkc5klIll0jc3v_-qKsWJSdI',
  authDomain: 'vaultdrop-53c41.firebaseapp.com',
  projectId: 'vaultdrop-53c41',
  storageBucket: 'vaultdrop-53c41.firebasestorage.app',
  messagingSenderId: '167182003690',
  appId: '1:167182003690:web:37734f6d06effcfcae1693',
};

const STORAGE_KEY = 'vaultdrop_firebase_config_v1';

export function isFirebaseConfigured(cfg) {
  if (!cfg || typeof cfg !== 'object') return false;
  const required = ['apiKey', 'authDomain', 'projectId', 'appId'];
  return required.every(
    (k) =>
      typeof cfg[k] === 'string' &&
      cfg[k].trim().length > 0 &&
      !cfg[k].includes('YOUR_')
  );
}

async function loadEnvModuleConfig() {
  try {
    const mod = await import('./firebase-env.js');
    if (isFirebaseConfigured(mod?.FIREBASE_CONFIG)) {
      return mod.FIREBASE_CONFIG;
    }
  } catch {
    // js/firebase-env.js is optional; the committed config is used by default.
  }
  return null;
}

export async function getActiveFirebaseConfig() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (isFirebaseConfigured(parsed)) {
        return { config: parsed, source: 'localStorage' };
      }
    }
  } catch {
    // Ignore storage read errors
  }

  const envConfig = await loadEnvModuleConfig();
  if (envConfig) {
    return { config: envConfig, source: 'env' };
  }

  if (isFirebaseConfigured(DEFAULT_FIREBASE_CONFIG)) {
    return { config: DEFAULT_FIREBASE_CONFIG, source: 'file' };
  }

  return { config: null, source: 'none' };
}

export function saveRuntimeFirebaseConfig(cfg) {
  if (!isFirebaseConfigured(cfg)) {
    throw new Error(
      'Please provide valid apiKey, authDomain, projectId, and appId fields.'
    );
  }
  localStorage.setItem(STORAGE_KEY, JSON.stringify(cfg));
}

export function clearRuntimeFirebaseConfig() {
  localStorage.removeItem(STORAGE_KEY);
}
