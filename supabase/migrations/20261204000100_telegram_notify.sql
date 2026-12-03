-- TUBETU: уведомления в Telegram о новых отзывах и рисунках.
-- Бот @tubetu_app_bot пишет Игорю лично (chat_id 1369212497).
-- Запустить один раз в Supabase → SQL Editor.
-- ВАЖНО: перед запуском Игорь сам заменяет ВСТАВЬТЕ_ТОКЕН_БОТА на токен из @BotFather.
-- Токен хранится в Supabase Vault (зашифрован), в код сайта и в репозиторий НЕ попадает.

create extension if not exists pg_net with schema extensions;

do $$
declare sid uuid;
begin
  select id into sid from vault.secrets where name = 'tg_bot_token';
  if sid is null then
    perform vault.create_secret('ВСТАВЬТЕ_ТОКЕН_БОТА', 'tg_bot_token', 'TUBETU: токен @tubetu_app_bot');
  else
    perform vault.update_secret(sid, 'ВСТАВЬТЕ_ТОКЕН_БОТА');
  end if;
end $$;

create or replace function public.tubetu_tg_notify()
returns trigger
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  tok text;
  msg text;
begin
  select decrypted_secret into tok from vault.decrypted_secrets where name = 'tg_bot_token' limit 1;
  if tok is null or tok like 'ВСТАВЬТЕ%' then
    return new;
  end if;

  if tg_table_name = 'reviews' then
    msg := '📝 Новый отзыв на tubetu.com (№' || new.id || ')' || E'\n\n'
        || new.name || case when coalesce(new.city, '') <> '' then ' · ' || new.city else '' end || E'\n'
        || '«' || new.text || '»' || E'\n\n'
        || 'На сайте появится после проверки. Напишите Claude: «отзыв ' || new.id || ' — да» или «нет».';
  elsif tg_table_name = 'drawings' then
    msg := '🎨 Новый рисунок на конкурс (№' || new.id || ')' || E'\n\n'
        || new.child_name
        || case when new.child_age is not null then ', ' || new.child_age || ' лет' else '' end
        || case when coalesce(new.hero, '') <> '' then E'\nГерой: ' || new.hero else '' end || E'\n\n'
        || 'Рисунок: https://zbgfuitelvmkrpzbpcrj.supabase.co/storage/v1/object/public/drawings/' || new.image_path || E'\n\n'
        || 'Напишите Claude: «рисунок ' || new.id || ' — да» или «нет».';
  else
    return new;
  end if;

  perform net.http_post(
    url := 'https://api.telegram.org/bot' || tok || '/sendMessage',
    body := jsonb_build_object('chat_id', 1369212497, 'text', msg, 'disable_web_page_preview', false),
    headers := '{"Content-Type": "application/json"}'::jsonb
  );
  return new;
exception when others then
  -- уведомление не должно мешать сохранить отзыв или рисунок
  return new;
end $$;

revoke all on function public.tubetu_tg_notify() from public, anon, authenticated;

drop trigger if exists tubetu_tg_notify_reviews on public.reviews;
create trigger tubetu_tg_notify_reviews
  after insert on public.reviews
  for each row execute function public.tubetu_tg_notify();

drop trigger if exists tubetu_tg_notify_drawings on public.drawings;
create trigger tubetu_tg_notify_drawings
  after insert on public.drawings
  for each row execute function public.tubetu_tg_notify();
