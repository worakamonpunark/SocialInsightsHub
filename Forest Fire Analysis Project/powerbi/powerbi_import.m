
    /* ===========================================
       PowerBI Data Import Script
       =========================================== */
    
    // Step 1: Import FACT table
    let
        Source = Excel.Workbook(File.Contents("wildfire_star_schema_Complete.xlsx"), null, true),
        FACT_Wildfire_Table = Source{[Item="FACT_Wildfire",Kind="Table"]}[Data],
        PromotedHeaders = Table.PromoteHeaders(FACT_Wildfire_Table, [PromoteAllScalars=true]),
        ChangedTypes = Table.TransformColumnTypes(PromotedHeaders,{
            {"fire_event_id", Int64.Type},
            {"geo_key", Int64.Type},
            {"report_date_key", Int64.Type},
            {"response_date_key", Int64.Type},
            {"completion_date_key", Int64.Type},
            {"cause_key", Int64.Type},
            {"org_key", Int64.Type},
            {"total_damage_area", type number},
            {"teng_rang_area", type number},
            {"bencha_area", type number},
            {"pine_area", type number},
            {"response_duration_hours", type number},
            {"fiscal_year", Int64.Type}
        })
    in
        ChangedTypes
    
    // Step 2: Import Geography Dimension
    let
        Source = Excel.Workbook(File.Contents("wildfire_star_schema_Complete.xlsx"), null, true),
        Geography_Table = Source{[Item="Geography",Kind="Table"]}[Data],
        PromotedHeaders = Table.PromoteHeaders(Geography_Table, [PromoteAllScalars=true]),
        ChangedTypes = Table.TransformColumnTypes(PromotedHeaders,{
            {"geo_key", Int64.Type},
            {"จังหวัด", type text},
            {"อำเภอ", type text},
            {"ตำบล", type text},
            {"หมู่ที่", type text},
            {"ภูมิภาค", type text}
        })
    in
        ChangedTypes
    
    // Step 3: Import Date Dimension  
    let
        Source = Excel.Workbook(File.Contents("wildfire_star_schema_Complete.xlsx"), null, true),
        Date_Table = Source{[Item="Date",Kind="Table"]}[Data],
        PromotedHeaders = Table.PromoteHeaders(Date_Table, [PromoteAllScalars=true]),
        ChangedTypes = Table.TransformColumnTypes(PromotedHeaders,{
            {"date_key", Int64.Type},
            {"full_date", type date},
            {"day", Int64.Type},
            {"month", Int64.Type},
            {"year", Int64.Type},
            {"year_buddhist", Int64.Type},
            {"fiscal_year", Int64.Type},
            {"month_name_thai", type text},
            {"season", type text},
            {"fire_risk_period", type text}
        })
    in
        ChangedTypes
    
    // Step 4: Import Cause Dimension
    let
        Source = Excel.Workbook(File.Contents("wildfire_star_schema_Complete.xlsx"), null, true),
        Cause_Table = Source{[Item="Cause",Kind="Table"]}[Data],
        PromotedHeaders = Table.PromoteHeaders(Cause_Table, [PromoteAllScalars=true]),
        ChangedTypes = Table.TransformColumnTypes(PromotedHeaders,{
            {"cause_key", Int64.Type},
            {"cause_name", type text},
            {"cause_category", type text},
            {"risk_level", type text}
        })
    in
        ChangedTypes
    
    // Step 5: Import Organization Dimension
    let
        Source = Excel.Workbook(File.Contents("wildfire_star_schema_Complete.xlsx"), null, true),
        Organization_Table = Source{[Item="Organization",Kind="Table"]}[Data],
        PromotedHeaders = Table.PromoteHeaders(Organization_Table, [PromoteAllScalars=true]),
        ChangedTypes = Table.TransformColumnTypes(PromotedHeaders,{
            {"org_key", Int64.Type},
            {"org_name", type text},
            {"org_type", type text}
        })
    in
        ChangedTypes
    