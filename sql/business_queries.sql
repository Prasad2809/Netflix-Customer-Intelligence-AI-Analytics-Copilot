-- Q01
SELECT c.country, COUNT(DISTINCT c.customer_id) active_customers FROM customers c JOIN subscriptions s USING(customer_id) WHERE s.subscription_status='Active' GROUP BY c.country;

-- Q02
SELECT plan_id,SUM(monthly_price) monthly_revenue,AVG(monthly_price) average_price FROM subscriptions WHERE subscription_status='Active' GROUP BY plan_id;

-- Q03
SELECT AVG(churned) churn_rate FROM churn_labels;

-- Q04
SELECT acquisition_channel,COUNT(*) customers,AVG(churned) churn_rate FROM customer_features GROUP BY 1 ORDER BY 2 DESC;

-- Q05
SELECT plan_id,AVG(age) average_age FROM customer_features GROUP BY 1;

-- Q06
SELECT c.title,SUM(v.watch_duration_minutes) minutes FROM viewing_activity v JOIN content c USING(content_id) GROUP BY c.content_id ORDER BY minutes DESC LIMIT 10;

-- Q07
SELECT c.content_type,c.genre,AVG(v.completion_percentage) completion FROM viewing_activity v JOIN content c USING(content_id) GROUP BY 1,2;

-- Q08
SELECT substr(payment_date,1,7) month,COUNT(*) failed FROM payments WHERE payment_status='Failed' AND payment_date>=date((SELECT MAX(payment_date) FROM payments),'-12 months','start of month','+1 month') GROUP BY 1 ORDER BY 1;

-- Q09
SELECT issue_category,AVG(resolution_time_hours) avg_hours FROM support_tickets GROUP BY 1;

-- Q10
SELECT customer_satisfaction_score,COUNT(*) n FROM support_tickets WHERE ticket_status IN ('Closed','Resolved') GROUP BY 1;

-- Q11
SELECT device_type,SUM(watch_duration_minutes) minutes FROM viewing_activity GROUP BY 1 ORDER BY 2 DESC;

-- Q12
SELECT sentiment_label,AVG(rating) avg_rating FROM customer_feedback GROUP BY 1;

-- Q13
SELECT substr(registration_date,1,4) year,acquisition_channel,COUNT(*) n FROM customers GROUP BY 1,2;

-- Q14
SELECT AVG(CASE WHEN lower(auto_renew) IN ('false','0') THEN 1.0 ELSE 0 END) off_rate FROM customer_features;

-- Q15
SELECT customer_id,COUNT(*) tickets FROM support_tickets GROUP BY 1 HAVING COUNT(*)>3 ORDER BY 2 DESC;

-- Q16
SELECT plan_id,SUM(monthly_price) revenue,RANK() OVER(ORDER BY SUM(monthly_price) DESC) revenue_rank FROM subscriptions WHERE subscription_status='Active' GROUP BY 1;

-- Q17
WITH x AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY customer_id ORDER BY ticket_date DESC,ticket_id DESC) rn FROM support_tickets) SELECT * FROM x WHERE rn=1;

-- Q18
WITH m AS (SELECT substr(registration_date,1,7) month,COUNT(*) n FROM customers GROUP BY 1) SELECT *,AVG(n) OVER(ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) moving_avg FROM m;

-- Q19
WITH m AS (SELECT customer_id,substr(viewing_date,1,7) month,SUM(watch_duration_minutes) minutes FROM viewing_activity GROUP BY 1,2), x AS (SELECT *,LAG(minutes) OVER(PARTITION BY customer_id ORDER BY month) prior,ROW_NUMBER() OVER(PARTITION BY customer_id ORDER BY month DESC) rn FROM m) SELECT * FROM x WHERE rn=1 AND minutes<prior;

-- Q20
WITH c AS (SELECT customer_id,substr(registration_date,1,7) cohort FROM customers), s AS (SELECT customer_id,MAX(CASE WHEN subscription_status='Active' THEN 1 ELSE 0 END) active FROM subscriptions GROUP BY 1) SELECT cohort,COUNT(*) n,AVG(CASE WHEN active=1 THEN 1.0 ELSE 0 END) current_active_rate FROM c LEFT JOIN s USING(customer_id) GROUP BY 1;

-- Q21
WITH c AS (SELECT country,AVG(churned) rate FROM customer_features GROUP BY 1), r AS (SELECT *,DENSE_RANK() OVER(ORDER BY rate DESC) rk FROM c) SELECT * FROM r WHERE rk<=5;

-- Q22
SELECT customer_id,payment_date,amount,SUM(amount) OVER(PARTITION BY customer_id ORDER BY payment_date,payment_id ROWS UNBOUNDED PRECEDING) running_total FROM payments WHERE payment_status='Success';

-- Q23
WITH m AS (SELECT customer_id,substr(viewing_date,1,7) month,SUM(watch_duration_minutes) minutes FROM viewing_activity GROUP BY 1,2), x AS (SELECT *,LAG(minutes,1) OVER(PARTITION BY customer_id ORDER BY month) p,LAG(minutes,2) OVER(PARTITION BY customer_id ORDER BY month) pp FROM m) SELECT * FROM x WHERE minutes<p AND p<pp;

-- Q24
SELECT substr(churn_date,1,7) month,COUNT(*) churned FROM churn_labels WHERE churned=1 GROUP BY 1 ORDER BY 1;

-- Q25
SELECT acquisition_channel,AVG(1.0-churned) retention FROM customer_features GROUP BY 1;

-- Q26
SELECT customer_id,clv,NTILE(4) OVER(ORDER BY clv) quartile FROM customer_features;

-- Q27
WITH x AS (SELECT c.country,t.issue_subcategory,COUNT(*) n FROM support_tickets t JOIN customers c USING(customer_id) GROUP BY 1,2), r AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY country ORDER BY n DESC,issue_subcategory) rn FROM x) SELECT * FROM r WHERE rn<=3;

-- Q28
SELECT customer_id,failed_count,plan_id FROM customer_features WHERE failed_count>=2 AND churn_risk>=0.6 ORDER BY failed_count DESC;

-- Q29
SELECT country,COUNT(*) customers,AVG(churned) churn_rate,AVG(clv) avg_spend FROM customer_features GROUP BY 1;

-- Q30
SELECT customer_id,plan_id,churn_risk,monthly_price,churn_risk*monthly_price at_risk_revenue FROM customer_features WHERE churned=0 ORDER BY at_risk_revenue DESC LIMIT 50;

-- Q31
WITH x AS (SELECT c.country,t.issue_subcategory,COUNT(*) n,AVG(t.resolution_time_hours) hours,AVG(t.customer_satisfaction_score) csat FROM support_tickets t JOIN customers c USING(customer_id) GROUP BY 1,2), r AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY country ORDER BY n DESC) rn FROM x) SELECT * FROM r WHERE rn<=5;

-- Q32
WITH x AS (SELECT *,NTILE(4) OVER(ORDER BY clv) quartile FROM customer_features) SELECT customer_id,clv,days_since_last_activity FROM x WHERE churned=1 AND quartile=4;

-- Q33
WITH x AS (SELECT customer_id,plan_id,LAG(plan_id) OVER(PARTITION BY customer_id ORDER BY subscription_start_date) prior FROM subscriptions) SELECT prior,plan_id,COUNT(*) migrations FROM x WHERE prior IS NOT NULL AND prior<>plan_id GROUP BY 1,2 ORDER BY 3 DESC;

-- Q34
SELECT substr(viewing_date,1,7) month,COUNT(DISTINCT customer_id) mau FROM viewing_activity GROUP BY 1 ORDER BY 1;

-- Q35
SELECT DISTINCT f.customer_id FROM customer_feedback f JOIN payments p USING(customer_id) WHERE lower(f.sentiment_label)='negative' AND p.payment_status='Failed' AND abs(julianday(f.feedback_date)-julianday(p.payment_date))<=14;

-- Q36
SELECT customer_id,days_since_last_activity,failed_rate,avg_csat,tenure_days,plan_id,churn_risk FROM customer_features ORDER BY churn_risk DESC;