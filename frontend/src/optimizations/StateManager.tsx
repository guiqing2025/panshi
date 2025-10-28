import React, { createContext, useContext, useReducer, useCallback, useMemo, useEffect, useRef } from 'react';
import { produce } from 'immer';
import { debounce, throttle } from 'lodash';

// 状态类型定义
interface AppState {
  user: {
    id: string | null;
    name: string | null;
    role: string | null;
    organization: string | null;
  };
  compliance: {
    analyses: any[];
    currentAnalysis: any | null;
    filters: {
      dateRange: [string, string] | null;
      riskLevel: string | null;
      organization: string | null;
    };
    pagination: {
      page: number;
      pageSize: number;
      total: number;
    };
  };
  ui: {
    theme: 'light' | 'dark';
    sidebarOpen: boolean;
    loading: boolean;
    notifications: Array<{
      id: string;
      type: 'success' | 'error' | 'warning' | 'info';
      message: string;
      timestamp: number;
    }>;
  };
  cache: {
    [key: string]: {
      data: any;
      timestamp: number;
      ttl: number;
    };
  };
}

// 动作类型定义
type AppAction =
  | { type: 'SET_USER'; payload: Partial<AppState['user']> }
  | { type: 'CLEAR_USER' }
  | { type: 'SET_COMPLIANCE_ANALYSES'; payload: any[] }
  | { type: 'SET_CURRENT_ANALYSIS'; payload: any | null }
  | { type: 'SET_COMPLIANCE_FILTERS'; payload: Partial<AppState['compliance']['filters']> }
  | { type: 'SET_COMPLIANCE_PAGINATION'; payload: Partial<AppState['compliance']['pagination']> }
  | { type: 'SET_THEME'; payload: AppState['ui']['theme'] }
  | { type: 'TOGGLE_SIDEBAR' }
  | { type: 'SET_LOADING'; payload: boolean }
  | { type: 'ADD_NOTIFICATION'; payload: Omit<AppState['ui']['notifications'][0], 'id' | 'timestamp'> }
  | { type: 'REMOVE_NOTIFICATION'; payload: string }
  | { type: 'CLEAR_NOTIFICATIONS' }
  | { type: 'SET_CACHE'; payload: { key: string; data: any; ttl?: number } }
  | { type: 'CLEAR_CACHE'; payload?: string }
  | { type: 'CLEAR_ALL_CACHE' };

// 初始状态
const initialState: AppState = {
  user: {
    id: null,
    name: null,
    role: null,
    organization: null,
  },
  compliance: {
    analyses: [],
    currentAnalysis: null,
    filters: {
      dateRange: null,
      riskLevel: null,
      organization: null,
    },
    pagination: {
      page: 1,
      pageSize: 10,
      total: 0,
    },
  },
  ui: {
    theme: 'light',
    sidebarOpen: true,
    loading: false,
    notifications: [],
  },
  cache: {},
};

// 状态管理器类
class StateManager {
  private static instance: StateManager;
  private state: AppState;
  private listeners: Set<(state: AppState) => void> = new Set();
  private middleware: Array<(action: AppAction, state: AppState) => AppAction | null> = [];
  private history: AppState[] = [];
  private maxHistorySize = 50;
  
  private constructor(initialState: AppState) {
    this.state = initialState;
    this.setupPersistence();
    this.setupMiddleware();
  }
  
  static getInstance(initialState?: AppState): StateManager {
    if (!StateManager.instance) {
      StateManager.instance = new StateManager(initialState || initialState);
    }
    return StateManager.instance;
  }
  
  // 获取当前状态
  getState(): AppState {
    return this.state;
  }
  
  // 订阅状态变化
  subscribe(listener: (state: AppState) => void): () => void {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  }
  
  // 分发动作
  dispatch(action: AppAction): void {
    // 应用中间件
    let processedAction = action;
    for (const middleware of this.middleware) {
      const result = middleware(processedAction, this.state);
      if (result === null) {
        return; // 中间件阻止了动作
      }
      processedAction = result;
    }
    
    // 保存历史状态
    this.saveHistory();
    
    // 更新状态
    this.state = this.reducer(this.state, processedAction);
    
    // 通知监听器
    this.listeners.forEach(listener => listener(this.state));
    
    // 持久化状态
    this.persistState();
  }
  
  // 状态更新器
  private reducer(state: AppState, action: AppAction): AppState {
    return produce(state, draft => {
      switch (action.type) {
        case 'SET_USER':
          Object.assign(draft.user, action.payload);
          break;
        case 'CLEAR_USER':
          draft.user = initialState.user;
          break;
        case 'SET_COMPLIANCE_ANALYSES':
          draft.compliance.analyses = action.payload;
          break;
        case 'SET_CURRENT_ANALYSIS':
          draft.compliance.currentAnalysis = action.payload;
          break;
        case 'SET_COMPLIANCE_FILTERS':
          Object.assign(draft.compliance.filters, action.payload);
          break;
        case 'SET_COMPLIANCE_PAGINATION':
          Object.assign(draft.compliance.pagination, action.payload);
          break;
        case 'SET_THEME':
          draft.ui.theme = action.payload;
          break;
        case 'TOGGLE_SIDEBAR':
          draft.ui.sidebarOpen = !draft.ui.sidebarOpen;
          break;
        case 'SET_LOADING':
          draft.ui.loading = action.payload;
          break;
        case 'ADD_NOTIFICATION':
          const notification = {
            ...action.payload,
            id: Math.random().toString(36).substr(2, 9),
            timestamp: Date.now(),
          };
          draft.ui.notifications.push(notification);
          break;
        case 'REMOVE_NOTIFICATION':
          draft.ui.notifications = draft.ui.notifications.filter(
            n => n.id !== action.payload
          );
          break;
        case 'CLEAR_NOTIFICATIONS':
          draft.ui.notifications = [];
          break;
        case 'SET_CACHE':
          draft.cache[action.payload.key] = {
            data: action.payload.data,
            timestamp: Date.now(),
            ttl: action.payload.ttl || 300000, // 5分钟默认TTL
          };
          break;
        case 'CLEAR_CACHE':
          if (action.payload) {
            delete draft.cache[action.payload];
          } else {
            draft.cache = {};
          }
          break;
        case 'CLEAR_ALL_CACHE':
          draft.cache = {};
          break;
      }
    });
  }
  
  // 设置中间件
  private setupMiddleware(): void {
    // 日志中间件
    this.middleware.push((action, state) => {
      console.log('Action:', action.type, action.payload);
      return action;
    });
    
    // 缓存中间件
    this.middleware.push((action, state) => {
      if (action.type === 'SET_CACHE') {
        // 检查缓存是否过期
        const cached = state.cache[action.payload.key];
        if (cached && Date.now() - cached.timestamp > cached.ttl) {
          // 缓存过期，清除
          this.dispatch({ type: 'CLEAR_CACHE', payload: action.payload.key });
        }
      }
      return action;
    });
  }
  
  // 设置持久化
  private setupPersistence(): void {
    // 从localStorage恢复状态
    const savedState = localStorage.getItem('app_state');
    if (savedState) {
      try {
        const parsedState = JSON.parse(savedState);
        this.state = { ...this.state, ...parsedState };
      } catch (error) {
        console.error('Failed to parse saved state:', error);
      }
    }
    
    // 监听页面卸载，保存状态
    window.addEventListener('beforeunload', () => {
      this.persistState();
    });
  }
  
  // 持久化状态
  private persistState(): void {
    try {
      localStorage.setItem('app_state', JSON.stringify(this.state));
    } catch (error) {
      console.error('Failed to persist state:', error);
    }
  }
  
  // 保存历史状态
  private saveHistory(): void {
    this.history.push({ ...this.state });
    if (this.history.length > this.maxHistorySize) {
      this.history.shift();
    }
  }
  
  // 撤销操作
  undo(): boolean {
    if (this.history.length > 0) {
      this.state = this.history.pop()!;
      this.listeners.forEach(listener => listener(this.state));
      return true;
    }
    return false;
  }
  
  // 获取缓存数据
  getCache(key: string): any | null {
    const cached = this.state.cache[key];
    if (cached && Date.now() - cached.timestamp <= cached.ttl) {
      return cached.data;
    }
    return null;
  }
  
  // 设置缓存
  setCache(key: string, data: any, ttl: number = 300000): void {
    this.dispatch({ type: 'SET_CACHE', payload: { key, data, ttl } });
  }
  
  // 清除过期缓存
  clearExpiredCache(): void {
    const now = Date.now();
    Object.keys(this.state.cache).forEach(key => {
      const cached = this.state.cache[key];
      if (now - cached.timestamp > cached.ttl) {
        this.dispatch({ type: 'CLEAR_CACHE', payload: key });
      }
    });
  }
}

// React Context
const StateContext = createContext<{
  state: AppState;
  dispatch: (action: AppAction) => void;
  getCache: (key: string) => any | null;
  setCache: (key: string, data: any, ttl?: number) => void;
} | null>(null);

// 状态提供者组件
export const StateProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const stateManager = StateManager.getInstance();
  const [state, setState] = React.useState(stateManager.getState());
  
  React.useEffect(() => {
    const unsubscribe = stateManager.subscribe(setState);
    return unsubscribe;
  }, [stateManager]);
  
  const dispatch = useCallback((action: AppAction) => {
    stateManager.dispatch(action);
  }, [stateManager]);
  
  const getCache = useCallback((key: string) => {
    return stateManager.getCache(key);
  }, [stateManager]);
  
  const setCache = useCallback((key: string, data: any, ttl?: number) => {
    stateManager.setCache(key, data, ttl);
  }, [stateManager]);
  
  return (
    <StateContext.Provider value={{ state, dispatch, getCache, setCache }}>
      {children}
    </StateContext.Provider>
  );
};

// 使用状态的Hook
export const useState = () => {
  const context = useContext(StateContext);
  if (!context) {
    throw new Error('useState must be used within a StateProvider');
  }
  return context;
};

// 选择器Hook
export const useSelector = <T,>(selector: (state: AppState) => T): T => {
  const { state } = useState();
  return useMemo(() => selector(state), [state, selector]);
};

// 动作创建器
export const actions = {
  setUser: (user: Partial<AppState['user']>) => ({
    type: 'SET_USER' as const,
    payload: user,
  }),
  clearUser: () => ({
    type: 'CLEAR_USER' as const,
  }),
  setComplianceAnalyses: (analyses: any[]) => ({
    type: 'SET_COMPLIANCE_ANALYSES' as const,
    payload: analyses,
  }),
  setCurrentAnalysis: (analysis: any | null) => ({
    type: 'SET_CURRENT_ANALYSIS' as const,
    payload: analysis,
  }),
  setComplianceFilters: (filters: Partial<AppState['compliance']['filters']>) => ({
    type: 'SET_COMPLIANCE_FILTERS' as const,
    payload: filters,
  }),
  setCompliancePagination: (pagination: Partial<AppState['compliance']['pagination']>) => ({
    type: 'SET_COMPLIANCE_PAGINATION' as const,
    payload: pagination,
  }),
  setTheme: (theme: AppState['ui']['theme']) => ({
    type: 'SET_THEME' as const,
    payload: theme,
  }),
  toggleSidebar: () => ({
    type: 'TOGGLE_SIDEBAR' as const,
  }),
  setLoading: (loading: boolean) => ({
    type: 'SET_LOADING' as const,
    payload: loading,
  }),
  addNotification: (notification: Omit<AppState['ui']['notifications'][0], 'id' | 'timestamp'>) => ({
    type: 'ADD_NOTIFICATION' as const,
    payload: notification,
  }),
  removeNotification: (id: string) => ({
    type: 'REMOVE_NOTIFICATION' as const,
    payload: id,
  }),
  clearNotifications: () => ({
    type: 'CLEAR_NOTIFICATIONS' as const,
  }),
  setCache: (key: string, data: any, ttl?: number) => ({
    type: 'SET_CACHE' as const,
    payload: { key, data, ttl },
  }),
  clearCache: (key?: string) => ({
    type: 'CLEAR_CACHE' as const,
    payload: key,
  }),
  clearAllCache: () => ({
    type: 'CLEAR_ALL_CACHE' as const,
  }),
};

// 性能优化Hook
export const useOptimizedSelector = <T,>(
  selector: (state: AppState) => T,
  deps: React.DependencyList = []
): T => {
  const { state } = useState();
  const selectorRef = useRef(selector);
  const depsRef = useRef(deps);
  
  // 更新选择器引用
  useEffect(() => {
    selectorRef.current = selector;
  }, [selector]);
  
  // 更新依赖引用
  useEffect(() => {
    depsRef.current = deps;
  }, deps);
  
  return useMemo(() => {
    return selectorRef.current(state);
  }, [state, depsRef.current]);
};

// 防抖Hook
export const useDebouncedDispatch = (delay: number = 300) => {
  const { dispatch } = useState();
  
  return useCallback(
    debounce((action: AppAction) => {
      dispatch(action);
    }, delay),
    [dispatch, delay]
  );
};

// 节流Hook
export const useThrottledDispatch = (delay: number = 100) => {
  const { dispatch } = useState();
  
  return useCallback(
    throttle((action: AppAction) => {
      dispatch(action);
    }, delay),
    [dispatch, delay]
  );
};

// 缓存Hook
export const useCache = (key: string, fetcher: () => Promise<any>, ttl: number = 300000) => {
  const { getCache, setCache } = useState();
  const [data, setData] = React.useState(() => getCache(key));
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState<Error | null>(null);
  
  const fetchData = useCallback(async () => {
    setLoading(true);
    setError(null);
    
    try {
      const result = await fetcher();
      setData(result);
      setCache(key, result, ttl);
    } catch (err) {
      setError(err as Error);
    } finally {
      setLoading(false);
    }
  }, [key, fetcher, ttl, setCache]);
  
  useEffect(() => {
    if (!data) {
      fetchData();
    }
  }, [data, fetchData]);
  
  return { data, loading, error, refetch: fetchData };
};

// 状态持久化Hook
export const usePersistedState = <T,>(
  key: string,
  defaultValue: T,
  ttl: number = 300000
): [T, (value: T) => void] => {
  const { getCache, setCache } = useCache();
  const [state, setState] = React.useState<T>(() => {
    const cached = getCache(key);
    return cached !== null ? cached : defaultValue;
  });
  
  const setPersistedState = useCallback((value: T) => {
    setState(value);
    setCache(key, value, ttl);
  }, [key, setCache, ttl]);
  
  return [state, setPersistedState];
};

// 状态管理器工具
export const stateUtils = {
  // 获取状态管理器实例
  getInstance: () => StateManager.getInstance(),
  
  // 清除所有状态
  clearAll: () => {
    const instance = StateManager.getInstance();
    instance.dispatch(actions.clearAllCache());
  },
  
  // 导出状态
  exportState: () => {
    const instance = StateManager.getInstance();
    return JSON.stringify(instance.getState(), null, 2);
  },
  
  // 导入状态
  importState: (stateJson: string) => {
    try {
      const state = JSON.parse(stateJson);
      const instance = StateManager.getInstance();
      // 这里需要实现状态导入逻辑
      console.log('Imported state:', state);
    } catch (error) {
      console.error('Failed to import state:', error);
    }
  },
  
  // 获取性能指标
  getPerformanceMetrics: () => {
    const instance = StateManager.getInstance();
    const state = instance.getState();
    
    return {
      cacheSize: Object.keys(state.cache).length,
      notificationCount: state.ui.notifications.length,
      analysisCount: state.compliance.analyses.length,
      memoryUsage: JSON.stringify(state).length,
    };
  },
};

export default StateManager;
