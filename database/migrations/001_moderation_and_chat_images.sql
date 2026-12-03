ALTER TABLE Products ADD COLUMN IF NOT EXISTS moderation_status varchar(20) NOT NULL DEFAULT 'pending';
ALTER TABLE Products DROP CONSTRAINT IF EXISTS products_moderation_status_check;
ALTER TABLE Products ADD CONSTRAINT products_moderation_status_check CHECK (moderation_status IN ('pending', 'approved', 'rejected'));
UPDATE Products SET moderation_status = 'approved' WHERE moderation_status = 'pending';
ALTER TABLE Messages ADD COLUMN IF NOT EXISTS image_filename varchar(255) NOT NULL DEFAULT '';
CREATE INDEX IF NOT EXISTS products_moderation_status_idx ON Products (moderation_status);
