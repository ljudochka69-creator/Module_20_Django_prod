SELECT "auth_user"."id", 
    "auth_user"."password", 
    "auth_user"."is_superuser", 
    "auth_user"."username", 
    "auth_user"."first_name", 
    "auth_user"."last_name", 
    "auth_user"."email", 
    "auth_user"."is_staff", 
    "auth_user"."is_active", 
    "auth_user"."date_joined" 
FROM "auth_user" 
WHERE "auth_user"."id" = 1 
LIMIT 21; 
args=(1,); 
alias
=default

SELECT "shopapp_product"."id", 
    "shopapp_product"."name", 
    "shopapp_product"."description", 
    "shopapp_product"."price", 
    "shopapp_product"."discount", 
    "shopapp_product"."created_at", 
    "shopapp_product"."archived", 
    "shopapp_product"."preview", 
    "shopapp_product"."created_by_id" 
FROM "shopapp_product" 
INNER JOIN "shopapp_order_products" 
ON ("shopapp_product"."id" = "shopapp_order_products"."product_id") 
WHERE "shopapp_order_products"."order_id" = 6 
ORDER BY "shopapp_product"."name" 
ASC, "shopapp_product"."price" 
ASC; 
args=(6,); 
alias=default

SELECT "shopapp_product"."id", 
    "shopapp_product"."name", 
    "shopapp_product"."description", 
    "shopapp_product"."price", 
    "shopapp_product"."discount", 
    "shopapp_product"."created_at", 
    "shopapp_product"."archived", 
    "shopapp_product"."preview", 
    "shopapp_product"."created_by_id" 
FROM "shopapp_product" 
WHERE "shopapp_product"."id" = 3 
LIMIT 21; args=(3,); alias=default
SELECT "shopapp_productimage"."id", 
    "shopapp_productimage"."product_id", 
    "shopapp_productimage"."image", 
    "shopapp_productimage"."description" 
FROM "shopapp_productimage" 
WHERE "shopapp_productimage"."product_id" 
IN (3); 
args=(3,); 
alias=default

SELECT "auth_user"."id", 
    "auth_user"."password", 
    "auth_user"."last_login", 
    "auth_user"."is_superuser", 
    "auth_user"."username", 
    "auth_user"."first_name", 
    "auth_user"."last_name", 
    "auth_user"."email", 
    "auth_user"."is_staff", 
    "auth_user"."is_active", 
    "auth_user"."date_joined" 
FROM "auth_user" 
WHERE "auth_user"."id" = 1 
LIMIT 21; 
args=(1,); 
alias=default
SELECT "shopapp_product"."id", 
    "shopapp_product"."name", 
    "shopapp_product"."description", 
    "shopapp_product"."price", 
    "shopapp_product"."discount", 
    "shopapp_product"."created_at", 
    "shopapp_product"."archived", 
    "shopapp_product"."preview", 
    "shopapp_product"."created_by_id" 
FROM "shopapp_product" 
    INNER JOIN "shopapp_order_products" 
    ON ("shopapp_product"."id" = "shopapp_order_products"."product_id") 
WHERE "shopapp_order_products"."order_id" = 1 
ORDER BY "shopapp_product"."name" 
ASC, "shopapp_product"."price" 
ASC; 
args=(1,); 
alias=default
