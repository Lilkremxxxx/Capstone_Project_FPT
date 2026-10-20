import { motion } from "framer-motion";

import { useAuth } from "@/app/providers/AuthProvider";
import { PageHeader } from "@/components/PageHeader";
import { itemVariants, listVariants } from "@/design/motion";
import { MfaSection } from "@/modules/security/components/MfaSection";
import { PasskeySection } from "@/modules/security/components/PasskeySection";

export function SecurityPage() {
  const { user, mfaSetupRequired } = useAuth();

  return (
    <motion.div variants={listVariants} initial="initial" animate="animate" className="space-y-6 p-5 md:p-8">
      <PageHeader eyebrow="Tài khoản" title="Bảo mật" description={user?.email} />

      {mfaSetupRequired ? (
        <motion.p variants={itemVariants} role="status" className="rounded-xl bg-warning/15 px-4 py-3 text-sm text-warning">
          Bạn cần bật xác thực 2 bước (TOTP hoặc passkey) trước khi dùng các khu vực quản trị và hệ thống.
        </motion.p>
      ) : null}

      <motion.section variants={itemVariants} aria-labelledby="mfa-h" className="surface max-w-2xl space-y-4 p-5">
        <h2 id="mfa-h" className="text-lg font-semibold">
          Xác thực 2 bước (TOTP)
        </h2>
        <MfaSection />
      </motion.section>

      <motion.section variants={itemVariants} aria-labelledby="passkey-h" className="surface max-w-2xl space-y-4 p-5">
        <h2 id="passkey-h" className="text-lg font-semibold">
          Passkey
        </h2>
        <PasskeySection />
      </motion.section>
    </motion.div>
  );
}
