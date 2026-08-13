# 모바일 앱 개발 온보딩 가이드 (Android / iOS)

> 대상 독자: React 웹 개발 경험이 있는 신입 프론트엔드 개발자  
> 전제 조건: HTML / CSS / JS / React 기초 이해 완료

---

## 목차

1. [웹 vs 모바일 앱: 무엇이 다른가?](#1-웹-vs-모바일-앱-무엇이-다른가)
2. [모바일 앱의 종류](#2-모바일-앱의-종류)
3. [React Native란?](#3-react-native란)
4. [개발 환경 설정](#4-개발-환경-설정)
5. [프로젝트 구조](#5-프로젝트-구조)
6. [핵심 컴포넌트](#6-핵심-컴포넌트)
7. [스타일링](#7-스타일링)
8. [내비게이션 (화면 전환)](#8-내비게이션-화면-전환)
9. [플랫폼 분기 처리](#9-플랫폼-분기-처리)
10. [기기 기능 접근](#10-기기-기능-접근)
11. [웹과의 핵심 차이점 요약](#11-웹과의-핵심-차이점-요약)
12. [실전 체크리스트](#12-실전-체크리스트)

---

## 1. 웹 vs 모바일 앱: 무엇이 다른가?

React로 웹을 개발한 경험이 있더라도, 모바일 앱은 동작 방식과 제약 조건이 다릅니다.

| 항목 | 웹 (브라우저) | 모바일 앱 |
|---|---|---|
| **실행 환경** | 브라우저 (Chrome, Safari 등) | 기기 OS (Android, iOS) |
| **배포 방법** | 서버에 파일 업로드 | 앱스토어 심사 후 배포 |
| **UI 구성 요소** | HTML 태그 (`div`, `p`, `button`) | 네이티브 컴포넌트 (`View`, `Text`, `Pressable`) |
| **스타일링** | CSS | StyleSheet (CSS 유사 객체) |
| **화면 전환** | URL 기반 라우팅 | 스택/탭 기반 내비게이션 |
| **기기 접근** | 제한적 (보안 정책) | 카메라, GPS, 알림 등 직접 접근 가능 |
| **인터넷 없이 사용** | 불가 (기본) | 가능 (오프라인 지원 설계 시) |

---

## 2. 모바일 앱의 종류

앱을 개발하는 방법은 크게 세 가지로 나뉩니다.

### 네이티브 앱 (Native App)

각 플랫폼의 공식 언어로 개발합니다.

| 플랫폼 | 언어 |
|---|---|
| Android | Kotlin (또는 Java) |
| iOS | Swift (또는 Objective-C) |

- **장점**: 성능 최적, 플랫폼 기능 100% 활용 가능
- **단점**: Android/iOS 코드를 각각 별도로 작성해야 합니다 (2배의 개발 비용)

### 크로스 플랫폼 앱 (Cross-Platform App)

하나의 코드베이스로 Android와 iOS를 동시에 개발합니다.

| 프레임워크 | 개발사 | 언어 |
|---|---|---|
| **React Native** | Meta | JavaScript / TypeScript |
| Flutter | Google | Dart |
| Capacitor / Ionic | Ionic | HTML, CSS, JS (웹뷰 기반) |

> 본 가이드는 **React Native**를 기준으로 설명합니다.  
> React 경험자가 가장 빠르게 진입할 수 있는 선택지입니다.

### 웹앱 / PWA (Progressive Web App)

웹 기술로 만들어 브라우저에서 실행하거나, 홈 화면에 추가해 앱처럼 사용합니다.  
앱스토어 배포 없이 운영할 수 있으나, 기기 기능 접근에 제약이 있습니다.

---

## 3. React Native란?

**React Native**는 React 문법으로 Android와 iOS 앱을 동시에 개발할 수 있는 **크로스 플랫폼 프레임워크**입니다.

```
개발자가 작성한 JS 코드
        ↓
  React Native 브리지
        ↓
 Android 네이티브 UI  /  iOS 네이티브 UI
```

### React와의 공통점

- 컴포넌트 기반 구조 동일
- `useState`, `useEffect` 등 React Hook 그대로 사용
- Props, State, 조건부 렌더링, 리스트 렌더링 개념 동일
- JavaScript / TypeScript 사용

### React와의 차이점

| React (웹) | React Native (앱) |
|---|---|
| `<div>` | `<View>` |
| `<p>`, `<span>` | `<Text>` |
| `<img>` | `<Image>` |
| `<button>` | `<Pressable>` 또는 `<TouchableOpacity>` |
| `<input>` | `<TextInput>` |
| `<ul>`, `<li>` | `<FlatList>` |
| CSS 파일 / Tailwind | `StyleSheet.create({})` |
| `onClick` | `onPress` |

> **모든 텍스트는 반드시 `<Text>` 컴포넌트 안에 있어야 합니다.**  
> 웹과 달리, `<View>` 안에 텍스트를 직접 쓰면 오류가 발생합니다.

---

## 4. 개발 환경 설정

React Native 프로젝트를 시작하는 방법은 두 가지입니다.

### Expo (권장 - 신입 개발자 기준)

**Expo**는 React Native 개발을 쉽게 시작할 수 있도록 도와주는 도구 모음입니다.  
복잡한 네이티브 설정 없이 즉시 개발을 시작할 수 있습니다.

```bash
# Expo CLI로 프로젝트 생성
npx create-expo-app@latest my-app

cd my-app
npx expo start
```

터미널에 QR 코드가 출력됩니다.  
스마트폰에 **Expo Go** 앱을 설치한 뒤 QR 코드를 스캔하면 실기기에서 바로 확인할 수 있습니다.

| 환경 | 방법 |
|---|---|
| 실제 기기 (권장) | Expo Go 앱으로 QR 스캔 |
| Android 에뮬레이터 | Android Studio 설치 후 AVD 실행 |
| iOS 시뮬레이터 | Mac + Xcode 설치 필요 |

> iOS 시뮬레이터는 **macOS에서만** 실행 가능합니다.  
> Windows 환경에서는 Android 에뮬레이터 또는 실기기를 사용하십시오.

---

## 5. 프로젝트 구조

Expo 프로젝트의 기본 구조입니다.

```
my-app/
├── app/                   # 화면(라우트) 파일 (Expo Router 사용 시)
│   ├── (tabs)/
│   │   ├── index.tsx      # 첫 번째 탭 (홈)
│   │   └── explore.tsx    # 두 번째 탭
│   └── _layout.tsx        # 레이아웃 및 내비게이션 설정
├── assets/                # 이미지, 폰트 등 정적 자원
├── components/            # 재사용 가능한 UI 컴포넌트
├── node_modules/
├── app.json               # Expo 앱 설정 (앱 이름, 아이콘, 권한 등)
├── package.json
└── tsconfig.json          # TypeScript 설정
```

### `app.json` 주요 설정

```json
{
  "expo": {
    "name": "My App",
    "slug": "my-app",
    "version": "1.0.0",
    "icon": "./assets/icon.png",
    "splash": {
      "image": "./assets/splash.png"
    },
    "ios": {
      "bundleIdentifier": "com.company.myapp"
    },
    "android": {
      "package": "com.company.myapp"
    }
  }
}
```

---

## 6. 핵심 컴포넌트

### View

웹의 `<div>`에 해당합니다. 레이아웃을 구성하는 기본 단위입니다.

```jsx
import { View } from 'react-native';

function Example() {
  return (
    <View style={{ flex: 1, padding: 16 }}>
      {/* 자식 컴포넌트 */}
    </View>
  );
}
```

### Text

화면에 표시되는 **모든 텍스트**는 반드시 `<Text>` 안에 작성해야 합니다.

```jsx
import { Text } from 'react-native';

function Example() {
  return (
    <Text style={{ fontSize: 18, fontWeight: 'bold', color: '#111' }}>
      안녕하세요
    </Text>
  );
}
```

### Image

```jsx
import { Image } from 'react-native';

function Example() {
  return (
    <>
      {/* 로컬 이미지 */}
      <Image source={require('./assets/logo.png')} style={{ width: 100, height: 100 }} />

      {/* 원격 URL 이미지 (width/height 필수) */}
      <Image
        source={{ uri: 'https://example.com/image.jpg' }}
        style={{ width: 200, height: 150 }}
      />
    </>
  );
}
```

### TextInput

웹의 `<input>`에 해당합니다.

```jsx
import { useState } from 'react';
import { TextInput, View, Text } from 'react-native';

function Example() {
  const [value, setValue] = useState('');

  return (
    <View>
      <TextInput
        value={value}
        onChangeText={(text) => setValue(text)}
        placeholder="입력하세요"
        style={{
          borderWidth: 1,
          borderColor: '#ccc',
          borderRadius: 8,
          padding: 12,
          fontSize: 16,
        }}
      />
      <Text>입력값: {value}</Text>
    </View>
  );
}
```

### Pressable

버튼 등 터치 가능한 영역을 만드는 컴포넌트입니다. (웹의 `onClick` → `onPress`)

```jsx
import { Pressable, Text } from 'react-native';

function Example() {
  return (
    <Pressable
      onPress={() => console.log('눌림')}
      style={({ pressed }) => ({
        backgroundColor: pressed ? '#1d4ed8' : '#3b82f6',
        paddingVertical: 12,
        paddingHorizontal: 24,
        borderRadius: 8,
      })}
    >
      <Text style={{ color: 'white', fontWeight: 'bold' }}>버튼</Text>
    </Pressable>
  );
}
```

### FlatList

긴 목록 데이터를 효율적으로 렌더링합니다. 웹의 `map()`과 달리, 화면에 보이는 항목만 렌더링하여 성능을 최적화합니다.

```jsx
import { FlatList, View, Text } from 'react-native';

const DATA = [
  { id: '1', title: '항목 1' },
  { id: '2', title: '항목 2' },
  { id: '3', title: '항목 3' },
];

function Example() {
  return (
    <FlatList
      data={DATA}
      keyExtractor={(item) => item.id}
      renderItem={({ item }) => (
        <View style={{ padding: 16, borderBottomWidth: 1, borderColor: '#eee' }}>
          <Text>{item.title}</Text>
        </View>
      )}
    />
  );
}
```

### ScrollView

콘텐츠가 화면을 넘칠 때 스크롤을 가능하게 합니다.  
단, 항목 수가 많은 리스트에는 `FlatList`를 사용하십시오.

```jsx
import { ScrollView, Text } from 'react-native';

function Example() {
  return (
    <ScrollView style={{ flex: 1 }}>
      <Text>긴 콘텐츠...</Text>
    </ScrollView>
  );
}
```

---

## 7. 스타일링

React Native는 CSS 파일을 사용하지 않습니다.  
`StyleSheet.create()`로 스타일 객체를 생성하거나, 인라인 스타일을 직접 작성합니다.

```jsx
import { View, Text, StyleSheet } from 'react-native';

function Card() {
  return (
    <View style={styles.card}>
      <Text style={styles.title}>카드 제목</Text>
      <Text style={styles.description}>카드 설명</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,          // Android 그림자 (Android 전용)
  },
  title: {
    fontSize: 18,
    fontWeight: '600',
    color: '#111',
    marginBottom: 4,
  },
  description: {
    fontSize: 14,
    color: '#666',
  },
});
```

### CSS와의 주요 차이점

| CSS | React Native StyleSheet |
|---|---|
| `font-weight: bold` | `fontWeight: 'bold'` (camelCase, 문자열) |
| `background-color: red` | `backgroundColor: 'red'` |
| `border-radius: 8px` | `borderRadius: 8` (단위 없음) |
| `display: flex` | 기본값이 flex (별도 선언 불필요) |
| `flex-direction: row` | `flexDirection: 'row'` |
| `box-shadow` | `shadowColor`, `shadowOffset` 등 분리 |

> React Native의 레이아웃 기본값은 `flexDirection: 'column'`입니다.  
> 웹(CSS)의 기본값인 `block`과 다르므로 주의하십시오.

---

## 8. 내비게이션 (화면 전환)

모바일 앱은 URL 대신 **스택(Stack)** 과 **탭(Tab)** 구조로 화면을 전환합니다.

### Expo Router (권장)

파일 기반 라우팅 방식으로, Next.js와 유사한 구조입니다.  
`app/` 폴더 안의 파일 구조가 곧 라우트 구조가 됩니다.

```
app/
├── index.tsx          →  "/" (홈 화면)
├── profile.tsx        →  "/profile"
├── (tabs)/
│   ├── _layout.tsx    →  탭 내비게이션 설정
│   ├── home.tsx       →  "/home" 탭
│   └── settings.tsx   →  "/settings" 탭
└── product/
    └── [id].tsx       →  "/product/123" (동적 라우트)
```

### 화면 이동

```jsx
import { router } from 'expo-router';

// 다음 화면으로 이동 (스택에 추가)
router.push('/profile');

// 현재 화면 교체
router.replace('/home');

// 뒤로 가기
router.back();
```

### 링크 컴포넌트

```jsx
import { Link } from 'expo-router';
import { View, Text } from 'react-native';

function Example() {
  return (
    <View>
      <Link href="/profile">
        <Text>프로필로 이동</Text>
      </Link>
    </View>
  );
}
```

### 탭 내비게이션 레이아웃 설정

```jsx
// app/(tabs)/_layout.tsx
import { Tabs } from 'expo-router';

export default function TabLayout() {
  return (
    <Tabs>
      <Tabs.Screen
        name="home"
        options={{
          title: '홈',
          tabBarIcon: () => { /* 아이콘 */ },
        }}
      />
      <Tabs.Screen
        name="settings"
        options={{ title: '설정' }}
      />
    </Tabs>
  );
}
```

---

## 9. 플랫폼 분기 처리

Android와 iOS는 동일한 코드로 동작하지만, 일부 동작이나 스타일이 다를 수 있습니다.  
`Platform` 모듈로 플랫폼을 감지하여 분기 처리합니다.

```jsx
import { Platform, StyleSheet, Text } from 'react-native';

function Example() {
  return (
    <Text style={styles.text}>플랫폼 분기 예시</Text>
  );
}

const styles = StyleSheet.create({
  text: {
    // Platform.select: 플랫폼에 따라 다른 값 반환
    ...Platform.select({
      ios: {
        fontFamily: 'Helvetica Neue',
      },
      android: {
        fontFamily: 'Roboto',
      },
    }),
    fontSize: 16,
  },
});
```

```jsx
// 조건부 컴포넌트 렌더링
import { Platform, View, Text } from 'react-native';

function Example() {
  return (
    <View>
      {Platform.OS === 'ios' && (
        <Text>iOS에서만 표시됩니다</Text>
      )}
      {Platform.OS === 'android' && (
        <Text>Android에서만 표시됩니다</Text>
      )}
    </View>
  );
}
```

---

## 10. 기기 기능 접근

Expo는 카메라, 위치, 알림 등 기기 기능을 쉽게 사용할 수 있는 패키지를 제공합니다.

### 위치 정보 (GPS)

```bash
npx expo install expo-location
```

```jsx
import { useEffect, useState } from 'react';
import * as Location from 'expo-location';
import { Text } from 'react-native';

function LocationExample() {
  const [location, setLocation] = useState(null);

  useEffect(() => {
    (async () => {
      // 사용자에게 위치 권한 요청
      const { status } = await Location.requestForegroundPermissionsAsync();
      if (status !== 'granted') return;

      const loc = await Location.getCurrentPositionAsync({});
      setLocation(loc);
    })();
  }, []);

  return (
    <Text>
      {location
        ? `위도: ${location.coords.latitude}, 경도: ${location.coords.longitude}`
        : '위치 가져오는 중...'}
    </Text>
  );
}
```

### 주요 Expo 패키지 목록

| 기능 | 패키지 |
|---|---|
| 카메라 | `expo-camera` |
| 이미지 선택 | `expo-image-picker` |
| 위치 정보 | `expo-location` |
| 푸시 알림 | `expo-notifications` |
| 보안 저장소 | `expo-secure-store` |
| 로컬 저장소 | `@react-native-async-storage/async-storage` |
| 기기 진동 | `expo-haptics` |

> Expo 패키지 설치 시에는 `npm install` 대신 **`npx expo install`** 을 사용하십시오.  
> Expo SDK 버전에 맞는 패키지 버전이 자동으로 선택됩니다.

### 권한(Permission) 처리 원칙

카메라, 위치, 알림 등 민감한 기기 기능은 **사용 전 반드시 사용자에게 권한을 요청**해야 합니다.  
권한이 거부된 경우를 항상 처리해야 하며, 권한 없이 접근하면 앱이 강제 종료됩니다.

```jsx
const { status } = await Location.requestForegroundPermissionsAsync();

if (status !== 'granted') {
  // 권한 거부 시 사용자에게 안내
  alert('위치 권한이 필요합니다.');
  return;
}
```

---

## 11. 웹과의 핵심 차이점 요약

React 웹 개발 경험자가 React Native에서 가장 자주 실수하는 항목을 정리합니다.

| 항목 | 웹 (React) | 모바일 (React Native) |
|---|---|---|
| **텍스트 출력** | `<div>텍스트</div>` 가능 | 반드시 `<Text>텍스트</Text>` |
| **클릭 이벤트** | `onClick` | `onPress` |
| **스크롤** | 브라우저가 자동 처리 | `<ScrollView>` 또는 `<FlatList>` 필요 |
| **스타일 단위** | `px`, `rem`, `%` | 단위 없는 숫자 (`16`, `100`) |
| **그림자** | `box-shadow` | `shadow*` (iOS) + `elevation` (Android) |
| **flex 기본 방향** | `row` | `column` |
| **폰트 굵기** | `bold` | `'bold'` (문자열) |
| **패키지 설치** | `pnpm add` | `npx expo install` |
| **배포** | 서버 업로드 | 앱스토어 심사 필요 |

---

## 12. 실전 체크리스트

### 환경 설정

- [ ] Node.js 및 pnpm이 설치되어 있는가?
- [ ] Expo Go 앱이 실기기에 설치되어 있는가?
- [ ] `npx expo start` 실행 후 QR 코드로 실기기 연결이 되는가?

### 컴포넌트 작성

- [ ] 모든 텍스트가 `<Text>` 컴포넌트 안에 있는가?
- [ ] 클릭 이벤트에 `onClick` 대신 `onPress`를 사용하는가?
- [ ] 긴 목록 데이터에 `map()` 대신 `<FlatList>`를 사용하는가?
- [ ] 화면을 넘치는 콘텐츠에 `<ScrollView>`를 적용하였는가?

### 스타일링

- [ ] 스타일 속성명이 camelCase로 작성되어 있는가? (`backgroundColor`, `fontSize` 등)
- [ ] 스타일 값에 `px` 등의 단위를 사용하지 않는가?
- [ ] Android 그림자는 `elevation`을, iOS 그림자는 `shadow*` 속성을 사용하는가?

### 기기 기능

- [ ] 기기 기능 사용 전 권한 요청 로직이 있는가?
- [ ] 권한 거부 시 앱이 정상적으로 동작하는가?
- [ ] Expo 패키지 설치 시 `npx expo install`을 사용하였는가?

---

## 참고 자료

- [React Native 공식 문서](https://reactnative.dev/docs/getting-started)
- [Expo 공식 문서](https://docs.expo.dev)
- [Expo Router 공식 문서](https://docs.expo.dev/router/introduction)
- [Expo SDK API 레퍼런스](https://docs.expo.dev/versions/latest)