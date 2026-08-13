# TanStack Query 핵심 실무 가이드 (React 서버 상태 관리)

본 문서는 프론트엔드 개발에 처음 투입되는 개발자를 대상으로, React 환경에서 TanStack Query(구 React Query)를 이용해 서버 상태(server state)를 관리하는 방법을 다룹니다. 가장 기초적이고 실무에서 빈번히 사용되는 기능 위주로 정리합니다. 예시 코드는 TanStack Query v5 API를 기준으로 작성되었습니다.

---

## 1. 개발 환경 세팅

### 1-1. 설치

```bash
npm install @tanstack/react-query
```

TanStack Query는 서버로부터 받아오는 데이터(API 응답)의 캐싱, 재요청, 동기화를 담당하는 라이브러리입니다. Zustand와 같은 클라이언트 상태 관리 도구와는 목적이 다르며, "서버에 존재하는 데이터"를 다루는 데 특화되어 있습니다.

### 1-2. QueryClient 및 Provider 설정

```tsx
// main.tsx
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import App from './App';

const queryClient = new QueryClient();

function Root() {
  return (
    <QueryClientProvider client={queryClient}>
      <App />
    </QueryClientProvider>
  );
}

export default Root;
```

- `QueryClient`: 모든 쿼리의 캐시와 설정을 관리하는 중앙 저장소입니다. 애플리케이션당 보통 하나만 생성합니다.
- `QueryClientProvider`: 생성한 `queryClient`를 하위 컴포넌트 트리 전체에서 사용할 수 있도록 React Context로 제공합니다. 이 Provider로 감싸지 않으면 이후 소개할 훅들을 사용할 수 없습니다.

---

## 2. 기본 데이터 조회: useQuery

```tsx
// components/TodoList.tsx
import { useQuery } from '@tanstack/react-query';

async function fetchTodos() {
  const res = await fetch('/api/todos');
  if (!res.ok) throw new Error('할 일 목록을 불러오지 못했습니다.');
  return res.json();
}

function TodoList() {
  const { data, isPending, isError, error } = useQuery({
    queryKey: ['todos'],
    queryFn: fetchTodos,
  });

  if (isPending) return <p>로딩 중...</p>;
  if (isError) return <p>에러 발생: {error.message}</p>;

  return (
    <ul>
      {data.map((todo: { id: number; title: string }) => (
        <li key={todo.id}>{todo.title}</li>
      ))}
    </ul>
  );
}

export default TodoList;
```

- `queryKey`: 해당 쿼리를 식별하는 고유한 키입니다. 배열 형태로 작성하며, 이 키를 기준으로 캐시가 저장되고 이후 재조회, 무효화(invalidate) 대상이 결정됩니다.
- `queryFn`: 실제 데이터를 가져오는 비동기 함수입니다. Promise를 반환해야 하며, 에러 발생 시 예외를 던지면(throw) TanStack Query가 이를 자동으로 감지합니다.
- `isPending`: 최초 요청이 아직 완료되지 않아 데이터가 없는 상태를 나타냅니다.
- `isError` / `error`: 요청이 실패했을 때의 상태와 에러 객체입니다.

---

## 3. queryKey에 변수 포함하기

```tsx
function useTodo(todoId: number) {
  return useQuery({
    queryKey: ['todos', todoId],
    queryFn: async () => {
      const res = await fetch(`/api/todos/${todoId}`);
      return res.json();
    },
  });
}
```

`queryKey`에 `todoId`와 같은 변수를 포함시키면, `todoId` 값이 다를 때마다 서로 다른 캐시로 관리됩니다. 예를 들어 `['todos', 1]`과 `['todos', 2]`는 완전히 별개의 데이터로 취급되어 각각 독립적으로 캐싱됩니다.

---

## 4. staleTime과 gcTime

```tsx
useQuery({
  queryKey: ['todos'],
  queryFn: fetchTodos,
  staleTime: 60 * 1000,     // 1분간 데이터를 fresh 상태로 간주
  gcTime: 5 * 60 * 1000,    // 5분간 미사용 캐시를 메모리에 보관
});
```

- `staleTime`: 데이터가 신선(fresh)하다고 간주되는 시간입니다. 이 시간 이내에는 컴포넌트가 다시 마운트되거나 창에 포커스가 돌아와도 재요청하지 않고 캐시를 그대로 사용합니다.
- `gcTime`: 어떤 컴포넌트도 더 이상 구독하지 않는 캐시 데이터를 메모리에서 실제로 제거(garbage collection)하기까지 대기하는 시간입니다.
- 기본값(`staleTime: 0`)에서는 요청이 매우 잦아질 수 있으므로, 자주 변하지 않는 데이터에는 적절한 `staleTime`을 설정하는 것이 실무에서 권장됩니다.

---

## 5. 데이터 변경: useMutation

```tsx
import { useMutation, useQueryClient } from '@tanstack/react-query';

function AddTodoForm() {
  const queryClient = useQueryClient();

  const mutation = useMutation({
    mutationFn: async (newTodo: { title: string }) => {
      const res = await fetch('/api/todos', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newTodo),
      });
      return res.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['todos'] });
    },
  });

  return (
    <button onClick={() => mutation.mutate({ title: '새 할 일' })}>
      {mutation.isPending ? '추가 중...' : '할 일 추가'}
    </button>
  );
}
```

- `useMutation`은 POST, PUT, DELETE와 같이 서버 데이터를 변경하는 작업에 사용합니다. `useQuery`와 달리 컴포넌트 렌더링 시 자동 실행되지 않고, `mutate()` 호출 시점에만 실행됩니다.
- `onSuccess` 콜백 안에서 `queryClient.invalidateQueries`를 호출하면, 지정한 `queryKey`와 일치하는 쿼리들을 오래된 데이터로 표시하고 자동으로 재요청하게 만듭니다. 목록에 새 항목을 추가한 직후 목록을 최신 상태로 갱신할 때 가장 흔히 사용하는 패턴입니다.

---

## 6. 조건부 쿼리 실행: enabled

```tsx
function UserProfile({ userId }: { userId: number | null }) {
  const { data } = useQuery({
    queryKey: ['user', userId],
    queryFn: () => fetch(`/api/users/${userId}`).then((res) => res.json()),
    enabled: userId !== null,
  });

  return <p>{data?.name ?? '사용자를 선택하세요'}</p>;
}
```

`enabled` 옵션이 `false`이면 `queryFn`이 실행되지 않고 쿼리가 대기 상태로 유지됩니다. 로그인 여부나 특정 값 존재 여부에 따라 요청 시점을 제어해야 할 때 사용합니다. 위 예시처럼 `userId`가 아직 없을 때 불필요한 요청을 막는 용도로 자주 활용됩니다.

---

## 7. 의존 쿼리 (Dependent Query)

```tsx
function UserPosts({ email }: { email: string }) {
  const { data: user } = useQuery({
    queryKey: ['user', email],
    queryFn: () => fetch(`/api/users?email=${email}`).then((res) => res.json()),
  });

  const { data: posts } = useQuery({
    queryKey: ['posts', user?.id],
    queryFn: () => fetch(`/api/posts?userId=${user.id}`).then((res) => res.json()),
    enabled: !!user?.id,
  });

  return <p>게시글 수: {posts?.length ?? 0}</p>;
}
```

하나의 쿼리 결과가 다른 쿼리의 입력값으로 필요한 경우, 두 번째 쿼리에 `enabled: !!user?.id`를 지정하여 앞선 쿼리가 완료된 이후에만 실행되도록 순서를 제어합니다.

---

## 8. QueryClient 옵션 전역 설정

```tsx
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 60 * 1000,
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});
```

- `retry`: 요청 실패 시 자동으로 재시도할 횟수입니다. 기본값은 3회이며, 실무에서는 불필요한 재시도를 줄이기 위해 낮추는 경우가 많습니다.
- `refetchOnWindowFocus`: 브라우저 창이 다시 포커스될 때 자동으로 재요청할지 여부입니다. 기본값은 `true`이며, 관리자 페이지처럼 최신성이 중요한 화면에서는 유지하고, 그 외에는 끄는 경우도 많습니다.

---

## 9. React Query Devtools

```bash
npm install @tanstack/react-query-devtools
```

```tsx
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';

function Root() {
  return (
    <QueryClientProvider client={queryClient}>
      <App />
      <ReactQueryDevtools initialIsOpen={false} />
    </QueryClientProvider>
  );
}
```

Devtools를 추가하면 화면 하단에 현재 등록된 모든 쿼리의 상태(fresh/stale, fetching 여부, 캐시된 데이터)를 실시간으로 확인할 수 있는 패널이 표시됩니다. 개발 중 캐싱 동작을 눈으로 직접 확인하는 데 매우 유용합니다.

---

## 10. React Router vs TanStack Router 간략 비교

| 항목 | React Router (v7) | TanStack Router |
|---|---|---|
| 생태계/성숙도 | 가장 널리 쓰이는 표준 라우터로, 자료와 사례가 풍부함 | 상대적으로 신생이나 빠르게 성장 중 |
| 타입 안전성 | 경로/파라미터가 문자열 기반이라 오타에 취약할 수 있음 | 라우트 트리, 파라미터, 검색 파라미터까지 컴파일 타임에 타입 검증 |
| 데이터 로딩 | 자체 loader/action API 제공, Remix 스타일에 가까움 | TanStack Query와의 통합이 특히 매끄러움 |
| 학습 곡선 | React 개발자에게 익숙한 선언적 방식 | 개념(라우트 컨텍스트, 검색 파라미터 스키마 등)이 다소 추가로 필요 |

### 신입 개발자 기준 권장 사항

처음 팀에 합류하는 신입 개발자라면, 대부분의 실무 코드베이스가 아직 React Router를 사용하고 있고 학습 자료와 커뮤니티 지원도 더 풍부하므로 **React Router**를 우선 학습하는 것을 권장합니다. 다만 소속 팀이 TypeScript 타입 안전성을 중시하거나 TanStack Query와의 긴밀한 연동이 필요한 프로젝트라면, **TanStack Router**가 더 적합할 수 있습니다. 이는 프로젝트 성격과 팀 컨벤션에 따라 달라지는 선택이므로, 실제 도입 여부는 팀 내에서 논의하는 것이 바람직합니다.

---

## 11. 실무 팁 (요약)

- 목록 조회처럼 재사용 빈도가 높은 쿼리에는 `queryKey`를 팀 내에서 일관된 규칙(예: `[리소스명, 파라미터]`)으로 관리하세요.
- 데이터 변경(mutation) 이후에는 관련 `queryKey`를 `invalidateQueries`로 무효화하는 것을 습관화하세요.
