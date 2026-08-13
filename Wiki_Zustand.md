# Zustand 핵심 실무 가이드 (React 상태관리)

본 문서는 프론트엔드 개발에 처음 투입되는 개발자를 대상으로, React 환경에서 Zustand를 이용해 전역 상태를 관리하는 방법을 다룹니다. 가장 기초적이고 실무에서 빈번히 사용되는 기능 위주로 정리합니다.

---

## 1. 개발 환경 세팅

### 1-1. 설치

```bash
npm install zustand
```

Zustand는 별도의 Provider 컴포넌트로 애플리케이션을 감싸지 않아도 되는 경량 상태관리 라이브러리입니다. Redux와 달리 boilerplate가 거의 없다는 점이 특징입니다.

### 1-2. TypeScript 사용 시 참고사항

```bash
npm install -D typescript @types/react
```

Zustand는 TypeScript를 기본적으로 지원하므로 별도의 타입 정의 패키지를 추가로 설치할 필요는 없습니다.

---

## 2. 기본 스토어 생성

```ts
// store/useCounterStore.ts
import { create } from 'zustand';

interface CounterState {
  count: number;
  increase: () => void;
  decrease: () => void;
  reset: () => void;
}

export const useCounterStore = create<CounterState>((set) => ({
  count: 0,
  increase: () => set((state) => ({ count: state.count + 1 })),
  decrease: () => set((state) => ({ count: state.count - 1 })),
  reset: () => set({ count: 0 }),
}));
```

- `create<CounterState>(...)`: 스토어를 생성하는 Zustand의 핵심 함수입니다. 제네릭으로 상태와 액션의 타입을 지정합니다.
- `set`: 상태를 변경할 때 사용하는 함수입니다. 이전 상태를 인자로 받아 새로운 상태의 일부만 반환하면, Zustand가 나머지 상태와 병합(merge)해줍니다.
- 상태(`count`)와 상태를 변경하는 액션(`increase`, `decrease`, `reset`)을 하나의 객체 안에 함께 정의하는 것이 Zustand의 기본 패턴입니다.

---

## 3. 컴포넌트에서 상태 사용하기

```tsx
// components/Counter.tsx
import { useCounterStore } from '../store/useCounterStore';

function Counter() {
  const count = useCounterStore((state) => state.count);
  const increase = useCounterStore((state) => state.increase);

  return (
    <div>
      <p>현재 값: {count}</p>
      <button onClick={increase}>+1</button>
    </div>
  );
}

export default Counter;
```

- `useCounterStore((state) => state.count)`처럼 셀렉터(selector) 함수를 전달하여, 스토어 전체가 아닌 필요한 값만 구독(subscribe)합니다.
- 이렇게 특정 값만 선택해서 구독하면, 스토어 내 다른 상태가 변경되어도 해당 값과 무관한 컴포넌트는 리렌더링되지 않습니다. 이는 Zustand 사용 시 성능 최적화의 핵심 원리입니다.

### 3-1. 잘못된 사용 예시 (지양해야 할 패턴)

```tsx
// 스토어 전체를 구독하는 방식 - 권장하지 않음
const { count, increase } = useCounterStore();
```

이 방식은 스토어 내 어떤 상태가 변경되더라도 해당 컴포넌트가 매번 리렌더링되므로, 상태 항목이 많아질수록 불필요한 리렌더링이 발생할 가능성이 높아집니다.

---

## 4. get을 이용한 현재 상태 참조

```ts
export const useCartStore = create<CartState>((set, get) => ({
  items: [],
  addItem: (item) => set({ items: [...get().items, item] }),
  getTotalPrice: () => get().items.reduce((sum, item) => sum + item.price, 0),
}));
```

`create`의 두 번째 인자인 `get`을 사용하면 액션 내부에서 현재 스토어의 최신 상태를 직접 참조할 수 있습니다. 다른 액션의 결과값을 조합하거나, 파생된 값을 계산할 때 활용됩니다.

---

## 5. 비동기 액션 처리

```ts
interface UserState {
  user: { id: number; name: string } | null;
  isLoading: boolean;
  fetchUser: (id: number) => Promise<void>;
}

export const useUserStore = create<UserState>((set) => ({
  user: null,
  isLoading: false,
  fetchUser: async (id) => {
    set({ isLoading: true });
    try {
      const res = await fetch(`/api/users/${id}`);
      const data = await res.json();
      set({ user: data, isLoading: false });
    } catch (error) {
      set({ isLoading: false });
      console.error('사용자 조회 실패:', error);
    }
  },
}));
```

Zustand의 액션은 일반 함수이므로 `async/await`를 그대로 사용할 수 있습니다. 별도의 미들웨어(예: redux-thunk)가 필요하지 않다는 점이 실무에서 자주 언급되는 장점입니다.

---

## 6. 여러 값을 동시에 구독하기 (얕은 비교)

```tsx
import { useShallow } from 'zustand/react/shallow';

function UserProfile() {
  const { user, isLoading } = useUserStore(
    useShallow((state) => ({ user: state.user, isLoading: state.isLoading }))
  );

  if (isLoading) return <p>로딩 중...</p>;
  return <p>{user?.name}</p>;
}
```

- 객체 형태로 여러 상태를 한 번에 선택하면, 매 렌더링마다 새로운 객체가 생성되어 불필요한 리렌더링이 발생할 수 있습니다.
- `useShallow`는 선택된 객체의 각 속성 값을 얕게(shallow) 비교하여, 실제 값이 바뀌지 않았다면 리렌더링을 방지합니다.

---

## 7. 스토어 외부에서 상태 접근하기

```ts
// React 컴포넌트가 아닌 일반 함수에서도 접근 가능
const currentCount = useCounterStore.getState().count;

useCounterStore.setState({ count: 100 });

const unsubscribe = useCounterStore.subscribe((state) => {
  console.log('상태 변경됨:', state.count);
});
```

- `getState()`와 `setState()`는 React 컴포넌트 외부, 즉 API 유틸 함수나 이벤트 핸들러 등에서도 스토어에 접근할 수 있게 해줍니다.
- `subscribe()`는 상태 변경을 직접 감지해야 하는 특수한 경우(로깅, 외부 라이브러리 연동 등)에 사용됩니다.

---

## 8. 미들웨어: devtools

```ts
import { devtools } from 'zustand/middleware';

export const useCounterStore = create<CounterState>()(
  devtools(
    (set) => ({
      count: 0,
      increase: () => set((state) => ({ count: state.count + 1 })),
    }),
    { name: 'CounterStore' }
  )
);
```

`devtools` 미들웨어를 적용하면 브라우저의 Redux DevTools 확장 프로그램을 통해 Zustand 스토어의 상태 변화 이력을 시각적으로 추적할 수 있습니다.

---

## 9. 미들웨어: persist (로컬 저장소 연동)

```ts
import { persist } from 'zustand/middleware';

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      token: null,
      setToken: (token) => set({ token }),
      logout: () => set({ token: null }),
    }),
    { name: 'auth-storage' } // localStorage에 저장될 key 이름
  )
);
```

`persist` 미들웨어는 스토어의 상태를 브라우저의 `localStorage`(기본값)에 자동으로 저장하고, 페이지 새로고침 시 복원합니다. 로그인 토큰과 같이 새로고침 후에도 유지되어야 하는 상태에 주로 사용됩니다.

---

## 10. 스토어 분리 (slice 패턴)

```ts
// store/useAppStore.ts
import { create } from 'zustand';

interface UserSlice {
  user: string | null;
  setUser: (user: string) => void;
}

interface CartSlice {
  items: string[];
  addItem: (item: string) => void;
}

export const useAppStore = create<UserSlice & CartSlice>((set) => ({
  user: null,
  setUser: (user) => set({ user }),
  items: [],
  addItem: (item) => set((state) => ({ items: [...state.items, item] })),
}));
```

하나의 스토어에 모든 상태를 담되, 타입과 관심사를 `UserSlice`, `CartSlice`처럼 논리 단위로 분리해 정의하면 스토어가 커지더라도 코드의 가독성과 유지보수성을 확보할 수 있습니다.

---

## 11. 실무 팁 (요약)

- 상태를 조회할 때는 스토어 전체가 아닌 필요한 값만 선택자로 구독해야 불필요한 리렌더링을 줄일 수 있습니다.
- 여러 값을 객체로 한 번에 선택할 때는 `useShallow`를 함께 사용하는 것이 안전합니다.
- 새로고침 후에도 유지되어야 하는 값(토큰, 테마 설정 등)에만 선택적으로 `persist`를 적용하세요.