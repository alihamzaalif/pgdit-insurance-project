# ShieldSure Insurance Project - ER Diagram

This diagram represents the current database schema for the ShieldSure Insurance Project, including the newly added user authentication references and the updated calculator fields.

```mermaid
erDiagram
    USER {
        int id PK
        string username
        string email
        string first_name
        string last_name
        string password
    }

    INSURANCE_COMPANY {
        int id PK
        string name
        string slug
        string description
        boolean is_active
        int display_order
    }

    INSURANCE_PRODUCT {
        int id PK
        int company_id FK
        string product_type
        string assessment_category
        string name
        string description
        boolean is_active
        string product_class
        string premium_rule
        string source_url
    }

    PRODUCT_PRICING {
        int id PK
        int product_id FK
        decimal base_premium_low
        decimal base_premium_medium
        decimal base_premium_high
        decimal income_factor_percent
        decimal age_surcharge_30
        decimal age_surcharge_40
        decimal age_surcharge_50
        decimal smoker_surcharge
        decimal health_condition_surcharge
        decimal dependent_surcharge
        decimal min_premium
        decimal max_premium
        decimal vehicle_year_surcharge
        decimal vehicle_suv_multiplier
        decimal vehicle_commercial_multiplier
        decimal revenue_factor_percent
        decimal employee_surcharge
        decimal high_risk_industry_surcharge
    }

    INSURANCE_ASSESSMENT {
        int id PK
        int user_id FK "Nullable"
        string category
        string full_name
        int age
        string gender
        decimal monthly_income
        string occupation
        string marital_status
        int num_dependents
        boolean is_smoker
        boolean has_health_condition
        string vehicle_make
        int vehicle_year
        string vehicle_type
        string business_name
        string business_type
        decimal annual_revenue
        int num_employees
        decimal sum_assured
        int policy_term_years
        string payment_mode
        string plan_code
        string riders
        decimal c_and_f_value
        string cargo_type
        string coverage_type
        string risk_level
        int risk_score
        datetime created_at
    }

    INSURANCE_QUOTE {
        int id PK
        int assessment_id FK
        int company_id FK
        int product_id FK
        string risk_level
        decimal estimated_premium "Nullable"
        string explanation
        boolean is_recommended
        int rank
        decimal net_premium
        decimal vat_rate
        decimal vat_amount
        decimal stamp_duty
        decimal gross_premium
        string status
        string source_url
    }

    INSURANCE_RECOMMENDATION {
        int id PK "Legacy Model"
        int user_id FK
        string full_name
        int age
        string gender
        decimal monthly_income
        string occupation
        string marital_status
        int num_dependents
        boolean is_smoker
        boolean has_health_condition
        string risk_level
        string recommended_plan
        decimal estimated_premium
        string explanation
        datetime created_at
    }

    %% Relationships
    USER ||--o{ INSURANCE_ASSESSMENT : "creates"
    USER ||--o{ INSURANCE_RECOMMENDATION : "receives"
    
    INSURANCE_COMPANY ||--o{ INSURANCE_PRODUCT : "offers"
    INSURANCE_COMPANY ||--o{ INSURANCE_QUOTE : "provides"
    
    INSURANCE_PRODUCT ||--|| PRODUCT_PRICING : "has"
    INSURANCE_PRODUCT ||--o{ INSURANCE_QUOTE : "quoted as"
    
    INSURANCE_ASSESSMENT ||--o{ INSURANCE_QUOTE : "generates"
```
