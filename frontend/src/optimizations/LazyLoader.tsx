import React, { Suspense, lazy, ComponentType, ReactNode } from 'react';
import {
  Box,
  CircularProgress,
  Typography,
  Alert,
  Card,
  CardContent,
  Skeleton
} from '@mui/material';
// 懒加载组件类型
type LazyComponentProps = {
  [key: string]: any;
};

// 懒加载配置
interface LazyLoadConfig {
  fallback?: ReactNode;
  errorBoundary?: boolean;
  retryCount?: number;
  retryDelay?: number;
  preload?: boolean;
  chunkName?: string;
}

// 默认加载组件
const DefaultLoadingComponent: React.FC = () => (
  <Box 
    display="flex" 
    justifyContent="center" 
    alignItems="center" 
    minHeight={200}
    flexDirection="column"
  >
    <CircularProgress size={40} />
    <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
      加载中...
    </Typography>
  </Box>
);

// 默认错误组件
const DefaultErrorComponent: React.FC<{ error?: Error; retry?: () => void }> = ({ 
  error, 
  retry 
}) => (
  <Alert 
    severity="error" 
    action={
      retry && (
        <button onClick={retry} style={{ background: 'none', border: 'none', cursor: 'pointer' }}>
          重试
        </button>
      )
    }
  >
    组件加载失败: {error?.message || '未知错误'}
  </Alert>
);

// 骨架屏组件
const SkeletonLoader: React.FC<{ variant?: 'card' | 'list' | 'table' }> = ({ 
  variant = 'card' 
}) => {
  if (variant === 'card') {
    return (
      <Card>
        <CardContent>
          <Skeleton variant="text" width="60%" height={24} />
          <Skeleton variant="text" width="40%" height={20} sx={{ mt: 1 }} />
          <Skeleton variant="rectangular" width="100%" height={120} sx={{ mt: 2 }} />
        </CardContent>
      </Card>
    );
  }
  
  if (variant === 'list') {
    return (
      <Box>
        {Array.from({ length: 5 }).map((_, index) => (
          <Box key={index} sx={{ mb: 2 }}>
            <Skeleton variant="text" width="80%" height={20} />
            <Skeleton variant="text" width="60%" height={16} />
          </Box>
        ))}
      </Box>
    );
  }
  
  if (variant === 'table') {
    return (
      <Box>
        <Skeleton variant="rectangular" width="100%" height={40} sx={{ mb: 1 }} />
        {Array.from({ length: 3 }).map((_, index) => (
          <Skeleton key={index} variant="rectangular" width="100%" height={32} sx={{ mb: 1 }} />
        ))}
      </Box>
    );
  }
  
  return <Skeleton variant="rectangular" width="100%" height={200} />;
};

// 懒加载包装器
class LazyLoader {
  private static cache = new Map<string, ComponentType<any>>();
  private static preloadQueue = new Set<string>();
  
  /**
   * 创建懒加载组件
   */
  static createLazyComponent<T extends LazyComponentProps>(
    importFunction: () => Promise<{ default: ComponentType<T> }>,
    config: LazyLoadConfig = {}
  ): ComponentType<T> {
    const {
      fallback = <DefaultLoadingComponent />,
      errorBoundary = true,
      retryCount = 3,
      retryDelay = 1000,
      preload = false,
      chunkName = 'lazy'
    } = config;
    
    // 生成缓存键
    const cacheKey = chunkName;
    
    // 检查缓存
    if (this.cache.has(cacheKey)) {
      return this.cache.get(cacheKey)!;
    }
    
    // 创建懒加载组件
    const LazyComponent = lazy(importFunction);
    
    // 缓存组件
    this.cache.set(cacheKey, LazyComponent);
    
    // 预加载
    if (preload) {
      this.preloadComponent(importFunction, chunkName);
    }
    
    // 包装组件
    const WrappedComponent: ComponentType<T> = (props) => {
      if (errorBoundary) {
        return (
          <ErrorBoundary fallback={fallback}>
            <Suspense fallback={fallback}>
              <LazyComponent {...props} />
            </Suspense>
          </ErrorBoundary>
        );
      }
      
      return (
        <Suspense fallback={fallback}>
          <LazyComponent {...props} />
        </Suspense>
      );
    };
    
    return WrappedComponent;
  }
  
  /**
   * 预加载组件
   */
  static async preloadComponent(
    importFunction: () => Promise<any>,
    chunkName: string
  ): Promise<void> {
    if (this.preloadQueue.has(chunkName)) {
      return;
    }
    
    this.preloadQueue.add(chunkName);
    
    try {
      await importFunction();
      console.log(`组件 ${chunkName} 预加载完成`);
    } catch (error) {
      console.error(`组件 ${chunkName} 预加载失败:`, error);
    } finally {
      this.preloadQueue.delete(chunkName);
    }
  }
  
  /**
   * 批量预加载组件
   */
  static async preloadComponents(
    components: Array<{
      importFunction: () => Promise<any>;
      chunkName: string;
    }>
  ): Promise<void> {
    const promises = components.map(({ importFunction, chunkName }) =>
      this.preloadComponent(importFunction, chunkName)
    );
    
    await Promise.all(promises);
  }
  
  /**
   * 清理缓存
   */
  static clearCache(): void {
    this.cache.clear();
    this.preloadQueue.clear();
  }
  
  /**
   * 获取缓存状态
   */
  static getCacheStatus(): {
    cachedComponents: string[];
    preloadingComponents: string[];
  } {
    return {
      cachedComponents: Array.from(this.cache.keys()),
      preloadingComponents: Array.from(this.preloadQueue)
    };
  }
}

// 错误边界组件
interface ErrorBoundaryState {
  hasError: boolean;
  error?: Error;
  retryCount: number;
}

class ErrorBoundary extends React.Component<
  { children: ReactNode; fallback?: ReactNode },
  ErrorBoundaryState
> {
  constructor(props: { children: ReactNode; fallback?: ReactNode }) {
    super(props);
    this.state = { hasError: false, retryCount: 0 };
  }
  
  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return { hasError: true, error, retryCount: 0 };
  }
  
  componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    console.error('懒加载组件错误:', error, errorInfo);
  }
  
  handleRetry = () => {
    this.setState({ hasError: false, error: undefined, retryCount: 0 });
  };
  
  render() {
    if (this.state.hasError) {
      return (
        <DefaultErrorComponent 
          error={this.state.error} 
          retry={this.handleRetry}
        />
      );
    }
    
    return this.props.children;
  }
}

// 路由懒加载组件
export const LazyRoute: React.FC<{
  importFunction: () => Promise<{ default: ComponentType<any> }>;
  fallback?: ReactNode;
  chunkName?: string;
}> = ({ importFunction, fallback, chunkName = 'route' }) => {
  const LazyComponent = LazyLoader.createLazyComponent(importFunction, {
    fallback,
    chunkName,
    preload: true
  });
  
  return <LazyComponent />;
};

// 页面懒加载组件
export const LazyPage: React.FC<{
  importFunction: () => Promise<{ default: ComponentType<any> }>;
  fallback?: ReactNode;
  chunkName?: string;
}> = ({ importFunction, fallback, chunkName = 'page' }) => {
  const LazyComponent = LazyLoader.createLazyComponent(importFunction, {
    fallback: fallback || <SkeletonLoader variant="card" />,
    chunkName,
    preload: true
  });
  
  return <LazyComponent />;
};

// 功能模块懒加载组件
export const LazyFeature: React.FC<{
  importFunction: () => Promise<{ default: ComponentType<any> }>;
  fallback?: ReactNode;
  chunkName?: string;
}> = ({ importFunction, fallback, chunkName = 'feature' }) => {
  const LazyComponent = LazyLoader.createLazyComponent(importFunction, {
    fallback: fallback || <SkeletonLoader variant="list" />,
    chunkName,
    preload: false
  });
  
  return <LazyComponent />;
};

// 图表懒加载组件
export const LazyChart: React.FC<{
  importFunction: () => Promise<{ default: ComponentType<any> }>;
  fallback?: ReactNode;
  chunkName?: string;
}> = ({ importFunction, fallback, chunkName = 'chart' }) => {
  const LazyComponent = LazyLoader.createLazyComponent(importFunction, {
    fallback: fallback || <SkeletonLoader variant="card" />,
    chunkName,
    preload: true
  });
  
  return <LazyComponent />;
};

// 预加载管理器
export class PreloadManager {
  private static preloadPromises = new Map<string, Promise<any>>();
  
  /**
   * 预加载组件
   */
  static async preload(
    importFunction: () => Promise<any>,
    chunkName: string
  ): Promise<void> {
    if (this.preloadPromises.has(chunkName)) {
      return this.preloadPromises.get(chunkName);
    }
    
    const promise = LazyLoader.preloadComponent(importFunction, chunkName);
    this.preloadPromises.set(chunkName, promise);
    
    return promise;
  }
  
  /**
   * 预加载多个组件
   */
  static async preloadMultiple(
    components: Array<{
      importFunction: () => Promise<any>;
      chunkName: string;
    }>
  ): Promise<void> {
    await LazyLoader.preloadComponents(components);
  }
  
  /**
   * 清理预加载缓存
   */
  static clearPreloadCache(): void {
    this.preloadPromises.clear();
  }
}

// 性能监控Hook
export const useLazyLoadPerformance = () => {
  const [metrics, setMetrics] = React.useState({
    loadTime: 0,
    errorCount: 0,
    successCount: 0
  });
  
  const trackLoadTime = React.useCallback((startTime: number) => {
    const loadTime = Date.now() - startTime;
    setMetrics(prev => ({
      ...prev,
      loadTime: Math.max(prev.loadTime, loadTime)
    }));
  }, []);
  
  const trackError = React.useCallback(() => {
    setMetrics(prev => ({
      ...prev,
      errorCount: prev.errorCount + 1
    }));
  }, []);
  
  const trackSuccess = React.useCallback(() => {
    setMetrics(prev => ({
      ...prev,
      successCount: prev.successCount + 1
    }));
  }, []);
  
  return {
    metrics,
    trackLoadTime,
    trackError,
    trackSuccess
  };
};

// 懒加载性能优化Hook
export const useLazyLoadOptimization = () => {
  const [isVisible, setIsVisible] = React.useState(false);
  const [hasLoaded, setHasLoaded] = React.useState(false);
  const elementRef = React.useRef<HTMLElement>(null);
  
  React.useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting && !hasLoaded) {
          setIsVisible(true);
          setHasLoaded(true);
        }
      },
      { threshold: 0.1 }
    );
    
    if (elementRef.current) {
      observer.observe(elementRef.current);
    }
    
    return () => observer.disconnect();
  }, [hasLoaded]);
  
  return {
    elementRef,
    isVisible,
    hasLoaded
  };
};

export default LazyLoader;
