#!/bin/bash
FILE="index.html"

# Créer un backup
cp "$FILE" "${FILE}.backup"

# Trouver et remplacer la section des politiques
sed -i '/showNewPolicyModal.value = true/,/saveNewPolicy/ {
    /showNewPolicyModal.value = true/a\
                newPolicy.value = {\
                    name: "",\
                    description: "",\
                    severity: "High",\
                    rule: "",\
                    action: "warn"\
                };
}' "$FILE"

# Ajouter la fonction saveNewPolicy si elle manque
if ! grep -q "saveNewPolicy" "$FILE"; then
    # Trouver la fin du script et ajouter avant
    sed -i '/return {/,/^[[:space:]]*}$/ {
        /^[[:space:]]*}$/i\
                saveNewPolicy() {\
                    if (!newPolicy.value.name.trim()) {\
                        alert("Please enter a policy name");\
                        return;\
                    }\
                    \
                    if (!newPolicy.value.rule.trim()) {\
                        alert("Please enter a rule condition");\
                        return;\
                    }\
                    \
                    const policy = {\
                        id: Date.now(),\
                        name: newPolicy.value.name,\
                        description: newPolicy.value.description,\
                        severity: newPolicy.value.severity,\
                        category: "Custom",\
                        rule: newPolicy.value.rule,\
                        action: newPolicy.value.action,\
                        enabled: true,\
                        created_at: new Date().toISOString()\
                    };\
                    \
                    policies.value.push(policy);\
                    showNewPolicyModal.value = false;\
                    newPolicy.value = {\
                        name: "",\
                        description: "",\
                        severity: "High",\
                        rule: "",\
                        action: "warn"\
                    };\
                    \
                    alert(`Policy "${policy.name}" added successfully!`);\
                },
    }' "$FILE"
fi

echo "✅ Politiques corrigées"
