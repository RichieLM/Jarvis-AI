from tools.permissions import Permission


class PermissionManager:
    def authorize(
        self,
        name: str,
        arguments: dict,
        permission: Permission,
    ) -> bool:
        if permission in {
            Permission.OBSERVE,
            Permission.SAFE_ACTION,
        }:
            return True

        if permission == Permission.CONFIRM:
            return self._confirm_action(name, arguments)

        if permission == Permission.DANGEROUS:
            return self._confirm_dangerous(name, arguments)

        return False

    def _confirm_action(
        self,
        name: str,
        arguments: dict,
    ) -> bool:
        print()
        print("Jarvis wants to modify your computer:")
        print(f"  Tool: {name}")
        print(f"  Arguments: {arguments}")

        answer = input("Allow? [y/N] ")

        return answer.strip().lower() in {"y", "yes"}

    def _confirm_dangerous(
        self,
        name: str,
        arguments: dict,
    ) -> bool:
        print()
        print("WARNING: Jarvis wants to perform a dangerous action:")
        print(f"  Tool: {name}")
        print(f"  Arguments: {arguments}")

        answer = input("Type YES to allow: ")

        return answer.strip() == "YES"