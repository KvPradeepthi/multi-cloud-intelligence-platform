/// <reference types="vite/client" />

declare global {
    interface ImportMetaEnv {
        readonly VITE_API_URL?: string;
        readonly VITE_API_KEY?: string;
        readonly VITE_SUPABASE_URL?: string;
        readonly VITE_SUPABASE_ANON_KEY?: string;
        readonly VITE_DEMO_MODE?: string;
    }
}
