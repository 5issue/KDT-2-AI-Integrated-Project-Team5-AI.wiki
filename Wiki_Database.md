```mermaid
erDiagram
    app_user {
        BIGINT user_id PK
        TIMESTAMP created_at
    }

    category {
        BIGSERIAL category_id PK
        VARCHAR category_type
        BIGINT parent_id
        VARCHAR name
        INTEGER depth
        JSONB metadata
        TIMESTAMP created_at
    }

    ingredient {
        BIGINT ingredient_id PK
        VARCHAR Key PK
        VARCHAR name
        VARCHAR normalized_name
        BIGINT ingredient_category_id
        BOOLEAN is_raw_material
        TEXT aliases
        JSONB nutrition
        VECTOR embedding
        TIMESTAMP created_at
        BOOLEAN is_pantry
    }

    product {
        BIGSERIAL product_id PK
        VARCHAR sku
        VARCHAR name
        BIGINT brand_id
        BIGINT category_id
        VARCHAR product_type
        VARCHAR storage_type
        VARCHAR origin_country
        NUMERIC weight_g
        INTEGER unit_count
        NUMERIC price
        INTEGER stock_quantity
        BOOLEAN is_active
        JSONB metadata
        VECTOR embedding
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }

    recipe {
        BIGSERIAL recipe_id PK
        VARCHAR name
        TEXT description
        BIGINT category_id
        VARCHAR cuisine_type
        VARCHAR difficulty
        INTEGER prep_time_min
        INTEGER cook_time_min
        NUMERIC servings
        VARCHAR cooking_method
        JSONB nutrition
        TEXT_ARRAY tags
        VECTOR embedding
        TIMESTAMPTZ created_at
        TEXT image_url
    }

    user_fridge {
        BIGINT ingredient_id PK
        BIGINT user_id PK, FK
        BIGSERIAL product_id PK, FK
        NUMERIC quantity
        VARCHAR unit
        TIMESTAMP expires_at
    }

    product_ingredient {
        BIGINT product_id PK, FK
        BIGINT ingredient_id PK, FK
        VARCHAR Key PK, FK
        NUMERIC quantity_g
        VARCHAR role
        NUMERIC ratio
    }

    recipe_ingredient {
        BIGINT recipe_id PK, FK
        BIGINT ingredient_id PK, FK
        VARCHAR Key PK, FK
        NUMERIC quantity
        VARCHAR unit
        BOOLEAN is_required
        VARCHAR purpose
    }

    recipe_step {
        INTEGER step_no PK
        BIGINT recipe_id PK, FK
        TEXT instruction
        TEXT image_url
        TIMESTAMPTZ created_at
        TIMESTAMPTZ updated_at
    }

    recipe_product {
        BIGINT recipe_id PK, FK
        BIGINT product_id PK, FK
        INTEGER recommendation_priority
        BOOLEAN is_substitute
    }

    order_header {
        BIGSERIAL order_id PK
        BIGINT user_id
        TIMESTAMP ordered_at
    }

    order_item {
        BIGINT order_id PK, FK
        BIGINT product_id PK, FK
        INTEGER quantity
        NUMERIC unit_price
    }

    user_product_affinity {
        BIGINT user_id PK, FK
        BIGINT product_id PK, FK
        INTEGER purchase_count
        TIMESTAMP last_purchased_at
        DOUBLE_PRECISION affinity_score
    }

    product_popularity {
        DATE period_start PK
        DATE period_end PK
        BIGINT product_id PK, FK
        INTEGER order_count
        INTEGER quantity_sold
        INTEGER cart_count
        INTEGER view_count
        DOUBLE_PRECISION popularity_score
    }

    bubble_keyword {
        TEXT keyword_id PK
        TEXT label
        TEXT description
        TEXT rule_type
        JSONB rule_spec
        INTEGER min_candidates
        INTEGER display_order
        BOOLEAN is_active
        TEXT rule_version
        TIMESTAMPTZ created_at
        TIMESTAMPTZ updated_at
    }

    storage_guideline {
        BIGINT storage_id PK
        BIGINT source_item_id
        TEXT source_food_name
        TEXT source_food_subtitle
        TEXT source_slot
        TEXT storage_location
        TEXT storage_context
        NUMERIC duration_min
        NUMERIC duration_max
        TEXT duration_unit
        TEXT duration_text
        TEXT storage_tips
        TIMESTAMPTZ created_at
        TIMESTAMPTZ updated_at
        BIGINT ingredient_id
        VARCHAR Key
    }

    app_user ||--o{ user_fridge : "owns"
    product ||--o{ user_fridge : "stocked_in"
    app_user ||--o{ user_product_affinity : "has"
    product ||--o{ user_product_affinity : "targeted_by"
    product ||--o{ product_ingredient : "contains"
    ingredient ||--o{ product_ingredient : "maps_to"
    recipe ||--o{ recipe_step : "has"
    recipe ||--o{ recipe_ingredient : "requires"
    ingredient ||--o{ recipe_ingredient : "used_in"
    recipe ||--o{ recipe_product : "recommends"
    product ||--o{ recipe_product : "recommended_for"
    order_header ||--o{ order_item : "contains"
    product ||--o{ order_item : "ordered_in"
    product ||--o{ product_popularity : "tracks"
```