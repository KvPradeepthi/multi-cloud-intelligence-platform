/**
 * Tests for API Client
 */

import { describe, it, expect, beforeEach, vi } from 'vitest';

const { mockAxiosInstance, requestInterceptors } = vi.hoisted(() => {
  const requestInterceptors: Array<(config: any) => any> = [];
  const mockAxiosInstance = {
    interceptors: {
      request: {
        use: vi.fn((onFulfilled: (config: any) => any) => {
          requestInterceptors.push(onFulfilled);
        }),
      },
      response: {
        use: vi.fn(),
      },
    },
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    patch: vi.fn(),
    delete: vi.fn(),
    defaults: {
      headers: {
        common: {} as Record<string, string>,
      },
    },
  };
  return { mockAxiosInstance, requestInterceptors };
});

vi.mock('axios', () => ({
  default: {
    create: vi.fn(() => mockAxiosInstance),
    isAxiosError: vi.fn((error: any) => Boolean(error?.isAxiosError)),
  },
}));

import { apiClient } from '@/lib/api-client';

function applyRequestInterceptors(config: any = { headers: {} }) {
  return requestInterceptors.reduce((cfg, fn) => fn(cfg), config);
}

describe('ApiClient', () => {
  beforeEach(() => {
    localStorage.clear();
    vi.clearAllMocks();
  });

  describe('GET requests', () => {
    it('should make GET request successfully', async () => {
      const mockResponse = {
        success: true,
        data: { id: 1, name: 'Test' },
      };

      mockAxiosInstance.get.mockResolvedValueOnce({ data: mockResponse });

      const result = await apiClient.get('/test');
      expect(result.success).toBe(true);
      expect(result.data).toEqual({ id: 1, name: 'Test' });
      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/test', undefined);
    });

    it('should include auth token in headers', async () => {
      localStorage.setItem('auth_token', 'test-token');

      let capturedHeaders: Record<string, string> = {};
      mockAxiosInstance.get.mockImplementationOnce(async () => {
        const intercepted = applyRequestInterceptors({ headers: {} });
        capturedHeaders = intercepted.headers;
        return { data: { success: true } };
      });

      await apiClient.get('/test');
      expect(capturedHeaders.Authorization).toBe('Bearer test-token');
    });

    it('should add correlation ID header', async () => {
      let capturedHeaders: Record<string, string> = {};
      mockAxiosInstance.get.mockImplementationOnce(async () => {
        const intercepted = applyRequestInterceptors({ headers: {} });
        capturedHeaders = intercepted.headers;
        return { data: { success: true } };
      });

      await apiClient.get('/test');
      expect(typeof capturedHeaders['X-Correlation-ID']).toBe('string');
      expect(capturedHeaders['X-Correlation-ID'].length).toBeGreaterThan(0);
    });
  });

  describe('POST requests', () => {
    it('should make POST request successfully', async () => {
      const mockResponse = {
        success: true,
        data: { id: 1 },
      };

      mockAxiosInstance.post.mockResolvedValueOnce({ data: mockResponse });

      const result = await apiClient.post('/test', { name: 'Test' });
      expect(result.success).toBe(true);
      expect(mockAxiosInstance.post).toHaveBeenCalledWith('/test', { name: 'Test' }, undefined);
    });
  });

  describe('Error handling', () => {
    it('should handle 401 errors', async () => {
      localStorage.setItem('auth_token', 'test-token');

      mockAxiosInstance.get.mockRejectedValueOnce({
        isAxiosError: true,
        message: 'Request failed with status code 401',
        response: {
          status: 401,
          data: { error: 'Unauthorized', message: 'Authentication required' },
        },
      });

      const result = await apiClient.get('/test');
      expect(result.success).toBe(false);
      expect(result.status).toBe(401);
      expect(result.error).toBe('Unauthorized');
    });

    it('should handle network errors', async () => {
      mockAxiosInstance.get.mockRejectedValueOnce(new Error('Network error'));

      const result = await apiClient.get('/test');
      expect(result.success).toBe(false);
      expect(result.status).toBe(500);
    });
  });

  describe('Token management', () => {
    it('should set auth token', () => {
      apiClient.setAuthToken('new-token');
      expect(localStorage.getItem('auth_token')).toBe('new-token');
    });

    it('should clear auth token', () => {
      localStorage.setItem('auth_token', 'test-token');
      apiClient.clearAuthToken();
      expect(localStorage.getItem('auth_token')).toBeNull();
    });
  });

  describe('Base URL', () => {
    it('should return base URL', () => {
      const baseUrl = apiClient.getBaseURL();
      expect(typeof baseUrl).toBe('string');
      expect(baseUrl.length).toBeGreaterThan(0);
    });
  });
});
