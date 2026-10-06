<html>
<body>
<!--StartFragment--><html><head></head><body><h1>EKS + CloudFront + S3 환경에서 DB <code inline="">image_url</code>을 Next.js <code inline="">next/image</code>로 제공하는 방법</h1><h2>1. 목적</h2><p>BE/AI 개발자가 DB에 <code inline="">image_url</code>을 문자열(TEXT/VARCHAR) 형태로 적재하고, 실제 값이 유효한 이미지 URL이라고 가정한다.</p><p>전체 인프라가 다음과 같은 구조일 때:</p><pre><code class="language-text">[Browser]
    │
    ▼
[Next.js FE]
    │
    │ &lt;Image src={image_url} /&gt;
    ▼
[CloudFront]
    │
    ▼
[S3]
</code></pre><p>또는 이미지 URL이 외부 이미지 서버를 직접 가리키는 경우:</p><pre><code class="language-text">[Browser]
    │
    ▼
[Next.js FE]
    │
    │ &lt;Image src={external_image_url} /&gt;
    ▼
[외부 이미지 서버]
</code></pre><p>DB의 <code inline="">image_url</code>을 그대로 FE에 전달해도 <code inline="">next/image</code>가 정상적으로 이미지를 표시할 수 있는지와, <code inline="">image_url = NULL</code>인 경우의 처리 방법을 정의한다.</p><hr><h1>2. 결론</h1><p><strong>가능하다.</strong></p><p>DB에 저장된 <code inline="">image_url</code>이 다음 조건을 만족한다면 BE가 URL 문자열을 FE에 전달하고, Next.js의 <code inline="">next/image</code>가 해당 이미지를 정상적으로 처리할 수 있다.</p><pre><code class="language-text">DB
 │
 │ image_url
 ▼
Spring Boot / FastAPI
 │
 │ JSON
 ▼
Next.js
 │
 │ &lt;Image src={image_url} /&gt;
 ▼
CloudFront / S3 또는 외부 이미지 서버
</code></pre><p>다만 중요한 점은:</p><blockquote><p><strong>DB에 저장된 URL이 유효하다는 것과 <code inline="">next/image</code>에서 사용할 수 있다는 것은 별개의 조건이다.</strong></p></blockquote><p>Next.js는 보안상의 이유로 외부 이미지 도메인을 명시적으로 허용해야 한다.</p><p>따라서 다음 두 가지를 확인해야 한다.</p><ol><li><p><code inline="">image_url</code> 자체가 실제 접근 가능한 URL인가?</p></li><li><p>해당 URL의 호스트가 Next.js <code inline="">images.remotePatterns</code> 또는 <code inline="">images.domains</code>에 허용되어 있는가?</p></li></ol><hr><h1>3. 권장 전체 구조</h1><p>가장 관리하기 쉬운 구조는 다음과 같다.</p><pre><code class="language-text">                         ┌─────────────────────┐
                         │       PostgreSQL    │
                         │                     │
                         │ image_url           │
                         │ ─────────────────── │
                         │ https://cdn.../a.jpg│
                         └──────────┬──────────┘
                                    │
                                    │ JSON
                                    ▼
                         ┌─────────────────────┐
                         │   Backend / AI API  │
                         │                     │
                         │ image_url 그대로    │
                         │ response            │
                         └──────────┬──────────┘
                                    │
                                    │ HTTPS
                                    ▼
                         ┌─────────────────────┐
                         │      Next.js FE     │
                         │       EKS           │
                         │                     │
                         │ &lt;Image             │
                         │   src={image_url}   │
                         │ /&gt;                  │
                         └──────────┬──────────┘
                                    │
                                    │ HTTPS
                                    ▼
                         ┌─────────────────────┐
                         │     CloudFront      │
                         │                     │
                         │ CDN / Cache         │
                         └──────────┬──────────┘
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │         S3          │
                         │                     │
                         │ /images/...         │
                         └─────────────────────┘
</code></pre><p>예:</p><pre><code class="language-text">DB

image_url
──────────────────────────────────────────────────────────────
https://cdn.example.com/images/products/apple-001.jpg
https://cdn.example.com/images/products/onion-002.jpg
NULL
</code></pre><p>FE에서는:</p><pre><code class="language-tsx">&lt;Image
  src={product.image_url}
  alt={product.name}
  width={300}
  height={300}
/&gt;
</code></pre><p>와 같이 사용할 수 있다.</p><hr><h1>4. 가장 중요한 URL 설계</h1><h2>4.1 S3 URL을 DB에 직접 저장하는 방법</h2><p>예:</p><pre><code class="language-text">https://my-bucket.s3.ap-northeast-2.amazonaws.com/images/apple.jpg
</code></pre><p>기술적으로 가능하지만 <strong>권장하지 않는다.</strong></p><p>이유:</p><pre><code class="language-text">FE
 │
 ▼
S3
</code></pre><p>가 되어 CDN을 사용하지 않게 될 수 있으며, 향후 버킷 구조나 접근 정책을 변경할 경우 DB의 URL을 대량으로 변경해야 할 수 있다.</p><hr><h1>5. 권장: CloudFront URL을 DB에 저장</h1><p>가능하면 다음과 같이 저장하는 것이 관리하기 편하다.</p><pre><code class="language-text">https://cdn.example.com/images/products/apple.jpg
</code></pre><p>또는 CloudFront 기본 도메인을 사용하는 경우:</p><pre><code class="language-text">https://d123456abcdef8.cloudfront.net/images/products/apple.jpg
</code></pre><p>구조:</p><pre><code class="language-text">DB
 │
 │ https://cdn.example.com/images/products/apple.jpg
 ▼
Next.js
 │
 ▼
CloudFront
 │
 ▼
S3
</code></pre><p>장점:</p><ul><li><p>CDN 캐시 사용</p></li><li><p>S3를 직접 노출하지 않을 수 있음</p></li><li><p>이미지 URL의 진입점을 CloudFront로 통일 가능</p></li><li><p>향후 S3 bucket 구조 변경에 대한 FE 영향 감소</p></li><li><p>이미지 캐싱 및 성능 관리가 쉬움</p></li></ul><p>특히 프로젝트에서 CloudFront + S3가 이미 구축되어 있다면 <strong>DB의 canonical image URL을 CloudFront URL로 통일하는 방식이 가장 단순하다.</strong></p><hr><h1>6. DB에는 URL을 어떻게 저장하는가?</h1><p>예를 들어:</p><pre><code class="language-sql">CREATE TABLE products (
    product_id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    image_url TEXT NULL
);
</code></pre><p>데이터:</p><pre><code class="language-text">product_id | name       | image_url
-----------+------------+-----------------------------------------------
1          | 사과       | https://cdn.example.com/products/apple.jpg
2          | 양파       | https://cdn.example.com/products/onion.jpg
3          | 당근       | NULL
</code></pre><p>여기서 DB는 이미지 자체를 저장하지 않는다.</p><pre><code class="language-text">DB
 └── image_url = "https://cdn.example.com/..."
</code></pre><p>실제 이미지:</p><pre><code class="language-text">S3
 └── products/
      ├── apple.jpg
      └── onion.jpg
</code></pre><hr><h1>7. BE가 해야 하는 일</h1><p>BE는 정상적인 URL을 DB에서 조회했다면 특별한 이미지 처리를 할 필요가 없다.</p><p>예:</p><pre><code class="language-json">{
  "productId": 1,
  "name": "사과",
  "imageUrl": "https://cdn.example.com/products/apple.jpg"
}
</code></pre><p>Spring Boot라면 DTO:</p><pre><code class="language-java">public record ProductResponse(
    Long productId,
    String name,
    String imageUrl
) {}
</code></pre><p>DB 값이:</p><pre><code class="language-text">https://cdn.example.com/products/apple.jpg
</code></pre><p>이면 그대로 반환한다.</p><hr><h1>8. AI 서버가 DB를 직접 조회하는 경우</h1><p>현재 프로젝트처럼 AI Serving Server가 별도 FastAPI로 구성되어 있다면 다음도 가능하다.</p><pre><code class="language-text">                  ┌─────────────────┐
                  │   PostgreSQL    │
                  └────────┬────────┘
                           │
              ┌────────────┴────────────┐
              │                         │
              ▼                         ▼
       Spring Boot BE              FastAPI AI
              │                         │
              │                         │
              └────────────┬────────────┘
                           │
                           ▼
                       Next.js
</code></pre><p>AI 추천 API가:</p><pre><code class="language-json">{
  "recipeId": 100,
  "title": "토마토 파스타",
  "imageUrl": "https://cdn.example.com/recipes/100.jpg"
}
</code></pre><p>를 반환해도 FE에서는 동일하게 사용할 수 있다.</p><p>중요한 것은 <strong>어느 서버가 URL을 반환하느냐가 아니라 URL 자체가 브라우저에서 접근 가능하고 Next.js가 해당 host를 허용했는가</strong>이다.</p><hr><h1>9. Next.js <code inline="">next/image</code>에서 가장 중요한 설정</h1><p>외부 URL을 사용한다면 <code inline="">next.config.js</code> 또는 <code inline="">next.config.ts</code>에 해당 도메인을 허용해야 한다.</p><h2>권장 방식: <code inline="">remotePatterns</code></h2><pre><code class="language-ts">import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  images: {
    remotePatterns: [
      {
        protocol: "https",
        hostname: "cdn.example.com",
        pathname: "/**",
      },
    ],
  },
};

export default nextConfig;
</code></pre><p>예를 들어 실제 CloudFront URL이:</p><pre><code class="language-text">https://d123456abcdef8.cloudfront.net/products/apple.jpg
</code></pre><p>라면:</p><pre><code class="language-ts">const nextConfig: NextConfig = {
  images: {
    remotePatterns: [
      {
        protocol: "https",
        hostname: "d123456abcdef8.cloudfront.net",
        pathname: "/**",
      },
    ],
  },
};

export default nextConfig;
</code></pre><p>로 설정할 수 있다.</p><hr><h1>10. 커스텀 CloudFront 도메인을 사용하는 경우</h1><p>실제 서비스에서는 다음 형태가 더 관리하기 좋다.</p><pre><code class="language-text">https://cdn.example.com
</code></pre><p>CloudFront:</p><pre><code class="language-text">cdn.example.com
       │
       ▼
CloudFront
       │
       ▼
S3
</code></pre><p>Next.js:</p><pre><code class="language-ts">images: {
  remotePatterns: [
    {
      protocol: "https",
      hostname: "cdn.example.com",
      pathname: "/**",
    },
  ],
}
</code></pre><p>DB:</p><pre><code class="language-text">https://cdn.example.com/products/apple.jpg
</code></pre><p>이렇게 <strong>DB / CloudFront / Next.js 설정을 동일한 CDN hostname 기준으로 통일</strong>할 수 있다.</p><hr><h1>11. <code inline="">next/image</code>의 동작 방식</h1><p>다음 코드:</p><pre><code class="language-tsx">&lt;Image
  src="https://cdn.example.com/products/apple.jpg"
  alt="사과"
  width={300}
  height={300}
/&gt;
</code></pre><p>을 사용하면 브라우저가 단순히 원본 URL을 직접 호출하는 것과 완전히 동일한 구조는 아니다.</p><p>Next.js Image Optimization을 사용하는 경우 대략:</p><pre><code class="language-text">Browser
   │
   │ image request
   ▼
Next.js Image Optimization
   │
   │ fetch
   ▼
https://cdn.example.com/products/apple.jpg
   │
   ▼
CloudFront
   │
   ▼
S3
</code></pre><p>와 같은 방식으로 동작한다.</p><p>따라서 중요한 조건이 하나 더 있다.</p><blockquote><p><strong>Next.js 서버가 CloudFront URL의 이미지를 가져올 수 있어야 한다.</strong></p></blockquote><hr><h1>12. EKS 환경에서도 가능한가?</h1><p>가능하다.</p><p>예:</p><pre><code class="language-text">AWS
│
├── EKS
│    └── Next.js
│
├── CloudFront
│
└── S3
</code></pre><p>Next.js가 EKS Pod에서 실행되고:</p><pre><code class="language-text">Next.js Pod
     │
     │ HTTPS
     ▼
CloudFront
     │
     ▼
S3
</code></pre><p>로 접근할 수 있으면 된다.</p><p>즉:</p><pre><code class="language-text">EKS + Next.js
        +
CloudFront + S3
</code></pre><p>는 서로 충돌하지 않는다.</p><hr><h1>13. 중요한 네트워크 조건</h1><p>CloudFront가 public HTTPS endpoint라면 일반적으로 Next.js 서버에서:</p><pre><code class="language-bash">curl -I https://cdn.example.com/products/apple.jpg
</code></pre><p>가 정상적으로 응답되어야 한다.</p><p>예:</p><pre><code class="language-http">HTTP/2 200
content-type: image/jpeg
content-length: ...
</code></pre><p>가 나오면 정상적인 접근 가능성을 확인할 수 있다.</p><p>반대로:</p><pre><code class="language-text">403 Forbidden
404 Not Found
Timeout
DNS resolution failure
</code></pre><p>등이 발생한다면 <code inline="">next/image</code> 문제가 아니라 <strong>CloudFront/S3 접근 구성 문제</strong>일 가능성이 높다.</p><hr><h1>14. S3를 Private으로 구성하는 경우</h1><p>권장되는 형태는:</p><pre><code class="language-text">Internet
   │
   ▼
CloudFront
   │
   ▼
S3 Private Bucket
</code></pre><p>이다.</p><p>즉:</p><pre><code class="language-text">S3 직접 접근
   X

CloudFront 접근
   O
</code></pre><p>형태로 구성할 수 있다.</p><p>CloudFront Origin Access Control(OAC)을 사용하여 CloudFront가 S3 객체를 가져오도록 구성한다.</p><p>이 경우 DB에는:</p><pre><code class="language-text">https://cdn.example.com/products/apple.jpg
</code></pre><p>를 저장한다.</p><p>S3 URL을 저장하지 않는다.</p><hr><h1>15. 외부 이미지 URL을 DB에 저장한 경우</h1><p>AI/데이터 수집 과정에서 다음처럼 외부 URL을 얻었다고 가정한다.</p><pre><code class="language-text">https://example.com/images/apple.jpg
</code></pre><p>이것도 <code inline="">next/image</code>에서 사용할 수 있다.</p><p>단:</p><pre><code class="language-ts">images: {
  remotePatterns: [
    {
      protocol: "https",
      hostname: "example.com",
      pathname: "/images/**",
    },
  ],
}
</code></pre><p>가 필요하다.</p><p>하지만 운영 서비스에서는 외부 이미지 URL을 그대로 의존하는 것에는 위험성이 있다.</p><hr><h1>16. 외부 URL을 그대로 사용하는 경우의 문제</h1><p>DB:</p><pre><code class="language-text">https://some-external-site.com/image/apple.jpg
</code></pre><p>이면:</p><pre><code class="language-text">Next.js
   │
   ▼
외부 서버
</code></pre><p>에 의존한다.</p><p>발생할 수 있는 문제:</p><ul><li><p>외부 서버가 이미지 삭제</p></li><li><p>URL 변경</p></li><li><p>외부 서버 장애</p></li><li><p>hotlink 차단</p></li><li><p>User-Agent 검사</p></li><li><p>Referer 검사</p></li><li><p>robots/CDN 정책</p></li><li><p>HTTP → HTTPS 변경</p></li><li><p>이미지 Content-Type 오류</p></li><li><p>403/404</p></li><li><p>외부 서버의 응답 속도 문제</p></li><li><p>저작권/사용권 문제</p></li></ul><p>특히 이미지 URL을 크롤링해서 확보한 경우에는 <strong>URL이 현재 유효하다는 것과 서비스에서 지속적으로 사용할 수 있다는 것은 다르다.</strong></p><hr><h1>17. 따라서 권장하는 데이터 파이프라인</h1><p>AI/데이터 담당자가 외부에서 이미지 URL을 얻었다면:</p><pre><code class="language-text">외부 이미지 URL
      │
      ▼
이미지 다운로드
      │
      ▼
S3 업로드
      │
      ▼
CloudFront
      │
      ▼
Canonical URL 생성
      │
      ▼
DB image_url 저장
</code></pre><p>예:</p><pre><code class="language-text">원본

https://external-site.com/apple.jpg
</code></pre><p>↓</p><p>S3:</p><pre><code class="language-text">s3://my-food-bucket/products/apple.jpg
</code></pre><p>↓</p><p>CloudFront:</p><pre><code class="language-text">https://cdn.example.com/products/apple.jpg
</code></pre><p>↓</p><p>DB:</p><pre><code class="language-text">image_url =
https://cdn.example.com/products/apple.jpg
</code></pre><p>이 구조가 장기적으로 가장 안정적이다.</p><hr><h1>18. <code inline="">image_url = NULL</code>인 경우</h1><p>DB:</p><pre><code class="language-text">image_url = NULL
</code></pre><p>이면 FE에서 <code inline="">&lt;Image&gt;</code>에 NULL을 그대로 넣으면 안 된다.</p><p>잘못된 예:</p><pre><code class="language-tsx">&lt;Image
  src={product.imageUrl}
  alt={product.name}
  width={300}
  height={300}
/&gt;
</code></pre><p>TypeScript 타입상 허용되지 않거나 런타임에서 문제가 발생할 수 있다.</p><hr><h1>19. 가장 단순한 FE 처리</h1><pre><code class="language-tsx">{product.imageUrl ? (
  &lt;Image
    src={product.imageUrl}
    alt={product.name}
    width={300}
    height={300}
  /&gt;
) : (
  &lt;div className="image-placeholder"&gt;
    이미지 없음
  &lt;/div&gt;
)}
</code></pre><p>즉:</p><pre><code class="language-text">image_url 존재
    │
    ├── YES → Image
    │
    └── NO  → Placeholder
</code></pre><hr><h1>20. 추천: 공통 Image 컴포넌트 만들기</h1><p>프로젝트 전체에서 이미지 처리를 통일하는 것이 좋다.</p><pre><code class="language-tsx">interface ProductImageProps {
  src: string | null;
  alt: string;
}

export function ProductImage({
  src,
  alt,
}: ProductImageProps) {
  if (!src) {
    return (
      &lt;div className="image-placeholder"&gt;
        이미지 없음
      &lt;/div&gt;
    );
  }

  return (
    &lt;Image
      src={src}
      alt={alt}
      width={300}
      height={300}
    /&gt;
  );
}
</code></pre><p>사용:</p><pre><code class="language-tsx">&lt;ProductImage
  src={product.imageUrl}
  alt={product.name}
/&gt;
</code></pre><p>이렇게 하면:</p><pre><code class="language-text">상품
레시피
재료
추천 상품
</code></pre><p>등에서 동일한 정책을 적용할 수 있다.</p><hr><h1>21. <code inline="">NULL</code>뿐만 아니라 잘못된 URL도 고려해야 한다</h1><p>실제 운영에서는 다음 상황도 발생할 수 있다.</p><pre><code class="language-text">NULL
""
"   "
https://example.com/deleted.jpg
https://example.com/403.jpg
https://example.com/not-image
</code></pre><p>따라서 FE에서는 최소한:</p><pre><code class="language-tsx">const hasImage =
  typeof product.imageUrl === "string" &amp;&amp;
  product.imageUrl.trim().length &gt; 0;
</code></pre><p>정도는 검사할 수 있다.</p><hr><h1>22. 이미지가 404인 경우</h1><p>다음은 중요한 차이가 있다.</p><pre><code class="language-text">image_url != NULL
</code></pre><p>이지만 실제 이미지가:</p><pre><code class="language-text">404 Not Found
</code></pre><p>일 수 있다.</p><p>예:</p><pre><code class="language-text">DB
 │
 │ https://cdn.example.com/a.jpg
 ▼
CloudFront
 │
 ▼
S3
 │
 └── a.jpg 없음
</code></pre><p>이 경우 DB 값 자체는 문자열이므로:</p><pre><code class="language-tsx">if (imageUrl)
</code></pre><p>검사를 통과한다.</p><p>따라서 <strong>NULL 처리와 이미지 로딩 실패 처리는 별도의 문제</strong>다.</p><hr><h1>23. 이미지 로딩 실패 처리</h1><p>Next.js <code inline="">Image</code>에서 fallback UI가 필요하다면 별도의 컴포넌트로 관리할 수 있다.</p><p>예:</p><pre><code class="language-tsx">"use client";

import Image from "next/image";
import { useState } from "react";

interface SafeImageProps {
  src: string | null;
  alt: string;
}

export function SafeImage({
  src,
  alt,
}: SafeImageProps) {
  const [error, setError] = useState(false);

  if (!src || error) {
    return (
      &lt;div className="image-placeholder"&gt;
        이미지 없음
      &lt;/div&gt;
    );
  }

  return (
    &lt;Image
      src={src}
      alt={alt}
      width={300}
      height={300}
      onError={() =&gt; setError(true)}
    /&gt;
  );
}
</code></pre><p>동작:</p><pre><code class="language-text">                 image_url
                    │
             ┌──────┴──────┐
             │             │
           NULL          존재
             │             │
             ▼             ▼
        Placeholder      Image
                           │
                    ┌──────┴──────┐
                    │             │
                   성공          실패
                    │             │
                    ▼             ▼
                  표시       Placeholder
</code></pre><hr><h1>24. BE에서 NULL을 어떻게 내려줄 것인가?</h1><p>가장 단순한 방법은:</p><pre><code class="language-json">{
  "productId": 1,
  "name": "사과",
  "imageUrl": "https://cdn.example.com/products/apple.jpg"
}
</code></pre><p>또는:</p><pre><code class="language-json">{
  "productId": 2,
  "name": "당근",
  "imageUrl": null
}
</code></pre><p>이다.</p><p><strong>BE가 임의의 placeholder URL을 만들어서 넣을 필요는 없다.</strong></p><p>예를 들어:</p><pre><code class="language-text">imageUrl = "https://cdn.example.com/default.jpg"
</code></pre><p>를 BE에서 강제로 넣는 것보다:</p><pre><code class="language-text">imageUrl = null
</code></pre><p>을 유지하고 FE가 UI 정책으로 placeholder를 표시하는 편이 데이터 의미상 명확하다.</p><hr><h1>25. 왜 NULL을 유지하는 것이 좋은가?</h1><p>DB에서:</p><pre><code class="language-text">NULL
</code></pre><p>은:</p><blockquote><p>이미지 데이터가 존재하지 않는다.</p></blockquote><p>라는 데이터 상태다.</p><p>반면:</p><pre><code class="language-text">https://cdn.example.com/default.jpg
</code></pre><p>는:</p><blockquote><p>실제 상품 이미지가 존재한다.</p></blockquote><p>처럼 보일 수 있다.</p><p>따라서 데이터 계층과 presentation 계층을 분리한다.</p><pre><code class="language-text">DB
 │
 └── image_url = NULL
          │
          ▼
BE
 │
 └── imageUrl = null
          │
          ▼
FE
 │
 └── Placeholder 표시
</code></pre><hr><h1>26. <code inline="">image_url</code>의 유효성 검증</h1><p>AI/BE가 URL을 적재할 때 최소한 다음 정도는 검증하는 것이 좋다.</p><pre><code class="language-text">1. NULL 여부
2. URL syntax
3. HTTPS 여부
4. HTTP response status
5. Content-Type
</code></pre><p>예:</p><pre><code class="language-text">URL
 │
 ├── URL 형식 정상?
 │       │
 │       └── 아니오 → NULL
 │
 ├── HTTPS?
 │       │
 │       └── 아니오 → 정책에 따라 제외
 │
 ├── HTTP 200?
 │       │
 │       └── 아니오 → 제외
 │
 └── image/jpeg
     image/png
     image/webp
         │
         ▼
       저장
</code></pre><hr><h1>27. 특히 Content-Type 확인</h1><p>URL이:</p><pre><code class="language-text">https://example.com/apple
</code></pre><p>이라고 해서 반드시 이미지라는 보장은 없다.</p><p>HTTP response:</p><pre><code class="language-http">Content-Type: image/jpeg
</code></pre><p>이면 정상적인 이미지일 가능성이 높다.</p><p>반면:</p><pre><code class="language-http">Content-Type: text/html
</code></pre><p>이면 URL 이름에 <code inline="">.jpg</code>가 없더라도 실제 응답은 HTML일 수 있다.</p><p>따라서 수집 단계에서:</p><pre><code class="language-text">HTTP status
Content-Type
Content-Length
</code></pre><p>등을 확인하는 것이 좋다.</p><hr><h1>28. URL validation과 실제 image validation은 구분해야 한다</h1><p>다음 두 가지는 다르다.</p><h3>URL validation</h3><pre><code class="language-text">https://cdn.example.com/a.jpg
</code></pre><p>형식이 올바른가?</p><h3>Resource validation</h3><pre><code class="language-text">GET https://cdn.example.com/a.jpg

HTTP 200
Content-Type: image/jpeg
</code></pre><p>실제 이미지가 존재하는가?</p><p>운영 데이터 품질 측면에서는 후자가 더 중요하다.</p><hr><h1>29. CloudFront 캐싱</h1><p>CloudFront + S3라면:</p><pre><code class="language-text">Browser
   │
   ▼
CloudFront
   │
   ├── Cache HIT
   │       └── 이미지 반환
   │
   └── Cache MISS
           │
           ▼
          S3
</code></pre><p>가 된다.</p><p>따라서 상품 이미지처럼 변경 빈도가 낮은 정적 이미지에는 CDN이 적합하다.</p><p>예:</p><pre><code class="language-text">/products/apple-v1.jpg
/products/apple-v2.jpg
</code></pre><p>처럼 파일명에 version/hash를 포함하면 캐시 invalidation 부담도 줄일 수 있다.</p><hr><h1>30. 파일명을 변경하지 않고 이미지를 교체하는 경우</h1><p>예:</p><pre><code class="language-text">/products/apple.jpg
</code></pre><p>를 계속 사용하면서 S3의 실제 이미지만 변경하면 CloudFront에 이전 이미지가 캐시되어 있을 수 있다.</p><p>따라서 가능하면:</p><pre><code class="language-text">apple.jpg
apple-v2.jpg
</code></pre><p>또는:</p><pre><code class="language-text">apple-abc123.jpg
</code></pre><p>처럼 version/hash 기반 URL을 사용하는 것이 좋다.</p><p>DB:</p><pre><code class="language-text">https://cdn.example.com/products/apple-abc123.jpg
</code></pre><hr><h1>31. Next.js Image Optimization과 CloudFront의 관계</h1><p>여기서 CDN이 두 개 등장할 수 있다는 점을 구분해야 한다.</p><pre><code class="language-text">Browser
   │
   ▼
Next.js Image Optimizer
   │
   ▼
CloudFront
   │
   ▼
S3
</code></pre><p>즉:</p><pre><code class="language-text">CloudFront = 원본 이미지 전달/CDN
Next/Image = 이미지 최적화
</code></pre><p>이다.</p><p>Next.js 자체를 CDN/이미지 서버처럼 생각하면 안 된다.</p><hr><h1>32. 이미지 최적화가 필요하지 않은 경우</h1><p>CloudFront에서 이미 이미지 CDN을 운영하고 있고, 원본 이미지가 적절하게 최적화되어 있다면:</p><pre><code class="language-tsx">&lt;Image
  src={imageUrl}
  alt={name}
  width={300}
  height={300}
  unoptimized
/&gt;
</code></pre><p>도 가능하다.</p><p>그러면 Next.js Image Optimization을 거치지 않고 URL을 직접 사용한다.</p><p>구조:</p><pre><code class="language-text">Browser
   │
   ▼
CloudFront
   │
   ▼
S3
</code></pre><p>다만 <code inline="">unoptimized</code>를 사용할지는 프로젝트의 이미지 최적화 정책에 따라 결정해야 한다.</p><p><strong>기본적으로는 <code inline="">next/image</code> 최적화를 사용하는 쪽을 먼저 검토하고, 성능/캐시 정책이 명확한 경우에만 <code inline="">unoptimized</code>를 선택하는 것이 좋다.</strong></p><hr><h1>33. 권장 아키텍처</h1><p>현재 프로젝트에서는 다음 구조가 가장 단순하다.</p><pre><code class="language-text">                  PostgreSQL
                      │
                      │ image_url
                      ▼
        ┌──────────────────────────┐
        │ Spring Boot / FastAPI    │
        │                          │
        │ imageUrl: string | null  │
        └────────────┬─────────────┘
                     │
                     │ JSON
                     ▼
             ┌───────────────┐
             │    Next.js     │
             │      EKS       │
             └───────┬───────┘
                     │
                     │ next/image
                     ▼
             ┌───────────────┐
             │  CloudFront   │
             └───────┬───────┘
                     │
                     ▼
                  ┌─────┐
                  │ S3  │
                  └─────┘
</code></pre><p>DB:</p><pre><code class="language-text">image_url TEXT NULL
</code></pre><p>BE:</p><pre><code class="language-json">{
  "imageUrl": "https://cdn.example.com/..."
}
</code></pre><p>또는:</p><pre><code class="language-json">{
  "imageUrl": null
}
</code></pre><p>FE:</p><pre><code class="language-tsx">&lt;SafeImage
  src={product.imageUrl}
  alt={product.name}
/&gt;
</code></pre><hr><h1>34. FE / BE / AI / Cloud 팀별 책임</h1><h2>AI / 데이터 개발자</h2><p>해야 할 일:</p><pre><code class="language-text">외부 이미지 URL 확보
        ↓
URL 유효성 확인
        ↓
필요하면 S3 업로드
        ↓
CloudFront URL 생성
        ↓
DB image_url 저장
</code></pre><p>DB에는 최종적으로 사용할 URL을 저장한다.</p><hr><h2>Backend</h2><p>해야 할 일:</p><pre><code class="language-text">DB image_url 조회
        ↓
DTO imageUrl로 전달
</code></pre><p>필요 이상의 이미지 처리를 하지 않는다.</p><p>권장:</p><pre><code class="language-json">{
  "imageUrl": "https://cdn.example.com/..."
}
</code></pre><p>이미지가 없으면:</p><pre><code class="language-json">{
  "imageUrl": null
}
</code></pre><hr><h2>Frontend</h2><p>해야 할 일:</p><pre><code class="language-text">imageUrl != null
        │
        ▼
next/image

imageUrl == null
        │
        ▼
placeholder
</code></pre><p>그리고 이미지 로딩 실패도 fallback 처리할 수 있다.</p><hr><h2>Cloud / Infra</h2><p>해야 할 일:</p><pre><code class="language-text">CloudFront
    │
    ▼
S3
</code></pre><p>구성 및:</p><ul><li><p>HTTPS</p></li><li><p>S3 접근 정책</p></li><li><p>CloudFront OAC</p></li><li><p>Cache Policy</p></li><li><p>CORS 필요 여부</p></li><li><p>도메인/ACM</p></li><li><p>캐시 정책</p></li></ul><p>등을 관리한다.</p><hr><h1>35. CORS에 대한 주의</h1><p>일반적인 <code inline="">&lt;img&gt;</code>/<code inline="">next/image</code> 사용에서 CORS가 항상 필요한 것은 아니다.</p><p>하지만 Next.js 서버가 외부 이미지를 fetch하는 구조에서는 <strong>Next.js 서버에서 해당 URL에 접근할 수 있어야 한다.</strong></p><p>따라서:</p><pre><code class="language-text">Browser → CloudFront
</code></pre><p>뿐 아니라:</p><pre><code class="language-text">Next.js Pod → CloudFront
</code></pre><p>접근도 확인하는 것이 좋다.</p><p>특히 CloudFront에서 특정:</p><pre><code class="language-text">Origin
Referer
Header
Cookie
User-Agent
</code></pre><p>등을 기준으로 접근을 제한했다면 Next.js Image Optimization 요청이 차단될 수 있다.</p><hr><h1>36. 실제 배포 전 테스트</h1><h2>1단계 — DB 확인</h2><pre><code class="language-sql">SELECT product_id, image_url
FROM products
LIMIT 20;
</code></pre><hr><h2>2단계 — 브라우저에서 직접 URL 확인</h2><pre><code class="language-text">https://cdn.example.com/products/apple.jpg
</code></pre><p>브라우저에서 이미지가 표시되는지 확인한다.</p><hr><h2>3단계 — HTTP 확인</h2><pre><code class="language-bash">curl -I "https://cdn.example.com/products/apple.jpg"
</code></pre><p>예상:</p><pre><code class="language-text">HTTP/2 200
content-type: image/jpeg
</code></pre><hr><h2>4단계 — EKS의 Next.js Pod에서 확인</h2><pre><code class="language-bash">curl -I "https://cdn.example.com/products/apple.jpg"
</code></pre><p>여기에서도 정상이어야 한다.</p><hr><h2>5단계 — Next.js 설정 확인</h2><pre><code class="language-ts">images: {
  remotePatterns: [
    {
      protocol: "https",
      hostname: "cdn.example.com",
      pathname: "/**",
    },
  ],
}
</code></pre><hr><h2>6단계 — 실제 FE 테스트</h2><pre><code class="language-tsx">&lt;Image
  src={product.imageUrl}
  alt={product.name}
  width={300}
  height={300}
/&gt;
</code></pre><hr><h1>37. 장애 상황별 원인</h1>
현상 | 가능성 높은 원인
-- | --
Invalid src prop | remotePatterns 미설정
이미지 403 | CloudFront/S3 접근 정책
이미지 404 | S3 객체 없음 또는 URL 오류
브라우저에서는 되는데 Next/Image 실패 | Next.js 서버의 외부 fetch 문제
DB URL이 NULL | 데이터 자체가 없음
URL은 존재하지만 이미지가 안 나옴 | 실제 resource가 삭제됨
일부 이미지만 실패 | 외부 URL 품질 문제
오래된 이미지 표시 | CloudFront/브라우저 캐시
이미지가 느림 | 원본 크기/CloudFront/Next Image 최적화 문제
hostname is not configured | Next.js remotePatterns 설정 문제
S3 직접 URL은 되는데 CloudFront URL 실패 | CloudFront origin/OAC 설정 문제

<hr><h1>38. 가장 권장하는 NULL/실패 정책</h1><p>데이터:</p><pre><code class="language-text">NULL
</code></pre><p>↓</p><p>FE:</p><pre><code class="language-text">Placeholder
</code></pre><p>데이터:</p><pre><code class="language-text">유효한 URL
</code></pre><p>↓</p><p>FE:</p><pre><code class="language-text">Image
</code></pre><p>데이터:</p><pre><code class="language-text">URL 존재
하지만 404/403
</code></pre><p>↓</p><p>FE:</p><pre><code class="language-text">Fallback Placeholder
</code></pre><p>즉:</p><pre><code class="language-text">                image_url
                    │
          ┌─────────┴─────────┐
          │                   │
        NULL                URL 존재
          │                   │
          ▼                   ▼
     Placeholder         Image 요청
                              │
                       ┌──────┴──────┐
                       │             │
                      성공          실패
                       │             │
                       ▼             ▼
                     표시        Placeholder
</code></pre><hr><h1>39. API 계약 권장 형태</h1><p>상품:</p><pre><code class="language-json">{
  "productId": 123,
  "name": "사과",
  "imageUrl": "https://cdn.example.com/products/apple.jpg"
}
</code></pre><p>이미지 없음:</p><pre><code class="language-json">{
  "productId": 124,
  "name": "양파",
  "imageUrl": null
}
</code></pre><p>추천 레시피:</p><pre><code class="language-json">{
  "recipeId": 1001,
  "title": "토마토 파스타",
  "imageUrl": "https://cdn.example.com/recipes/1001.jpg"
}
</code></pre><p>이미지 없음:</p><pre><code class="language-json">{
  "recipeId": 1002,
  "title": "김치찌개",
  "imageUrl": null
}
</code></pre><p><strong>별도의 image API를 만들 필요는 없다.</strong></p><hr><h1>40. 최종 권장안</h1><p>현재 프로젝트에서는 다음 정책으로 정리하는 것이 가장 적절하다.</p><h3>DB</h3><pre><code class="language-sql">image_url TEXT NULL
</code></pre><h3>이미지 원본</h3><pre><code class="language-text">S3
</code></pre><h3>외부 공개/접근 URL</h3><pre><code class="language-text">CloudFront
</code></pre><h3>DB 저장값</h3><pre><code class="language-text">https://cdn.example.com/...
</code></pre><h3>BE / AI</h3><pre><code class="language-text">DB image_url을 그대로 반환
</code></pre><h3>FE</h3><pre><code class="language-text">next/image
</code></pre><h3>Next.js 설정</h3><pre><code class="language-ts">images: {
  remotePatterns: [
    {
      protocol: "https",
      hostname: "cdn.example.com",
      pathname: "/**",
    },
  ],
}
</code></pre><h3>NULL</h3><pre><code class="language-text">imageUrl === null
→ Placeholder
</code></pre><h3>URL이 죽은 경우</h3><pre><code class="language-text">Image onError
→ Placeholder
</code></pre><h3>데이터 수집 시</h3><pre><code class="language-text">외부 URL
→ 유효성 확인
→ 가능하면 S3로 수집
→ CloudFront URL 생성
→ DB 저장
</code></pre><hr><h1>41. 팀 간 합의할 핵심 사항</h1><p>프로젝트에서는 아래 6가지만 FE/BE/AI/Cloud가 합의하면 된다.</p><pre><code class="language-text">① DB image_url은 TEXT NULL 허용

② 실제 서비스 이미지 URL은 CloudFront URL을 사용

③ BE/AI는 imageUrl을 문자열 또는 null로 반환

④ FE는 next/image의 remotePatterns에 CloudFront hostname 등록

⑤ imageUrl == null이면 FE placeholder 표시

⑥ URL이 존재해도 404/403일 수 있으므로 FE 이미지 로딩 실패 fallback 처리
</code></pre><p>최종적으로는 다음과 같은 계약이다.</p><pre><code class="language-text">                ┌──────────────────┐
                │    PostgreSQL    │
                │                  │
                │ image_url TEXT   │
                │ NULL 가능        │
                └────────┬─────────┘
                         │
                         ▼
                ┌──────────────────┐
                │   BE / AI API    │
                │                  │
                │ imageUrl: string │
                │       | null     │
                └────────┬─────────┘
                         │
                         ▼
                ┌──────────────────┐
                │     Next.js      │
                │      EKS         │
                └────────┬─────────┘
                         │
                    next/image
                         │
                 ┌───────┴────────┐
                 │                │
              URL 존재           NULL
                 │                │
                 ▼                ▼
             CloudFront       Placeholder
                 │
                 ▼
                 S3
</code></pre><p><strong>따라서 질문의 전제처럼 AI/BE 개발자가 DB에 <code inline="">image_url</code>을 문자열로 적재했고 그 URL이 실제로 유효하다면, EKS 자체는 장애 요인이 아닙니다.</strong> <code inline="">Next.js → CloudFront → S3</code> 접근 경로와 <code inline="">next/image</code>의 외부 hostname 허용 설정만 맞으면 정상적으로 사용할 수 있습니다.</p><p>가장 중요한 운영 원칙은 <strong>DB에는 S3 내부 주소보다 서비스용 CloudFront URL을 저장하고, <code inline="">NULL</code>은 데이터 계층에서 그대로 유지하며 placeholder 처리는 FE에서 담당하는 것</strong>입니다.</p></body></html><!--EndFragment-->
</body>
</html>