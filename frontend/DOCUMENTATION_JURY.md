# ECR Pit Assistant - Documentation Technique
## Assistant IA pour Mécaniciens d'Endurance

---

## 🎯 VISION GÉNÉRALE

**ECR Pit Assistant** est un assistant IA conçu pour les mécaniciens d'une écurie d'endurance (course de 24 heures). Il permet de poser des questions techniques et d'obtenir des réponses basées sur la documentation de l'écurie.

### Objectif
Fournir aux mécaniciens un accès rapide et fiable à la documentation technique pendant les arrêts aux stands, avec un système de traçabilité des sources et de niveaux de confiance.

---

## 🏗️ ARCHITECTURE DU PROJET

### Structure des fichiers

```
frontend/
├── src/
│   ├── App.tsx                 # Composant principal, gère la navigation
│   ├── main.tsx                # Point d'entrée React
│   ├── index.css               # Styles globaux (Tailwind + polices)
│   ├── types.ts                # Types TypeScript (Citation, Message, etc.)
│   ├── api.ts                  # Logique de communication avec l'API
│   │
│   ├── components/
│   │   ├── Home.tsx            # Page d'accueil (circuit + questions)
│   │   ├── Chat.tsx            # Page de chat (questions/réponses)
│   │   ├── Circuit.tsx         # Circuit animé (SVG)
│   │   ├── AnswerPanel.tsx     # Panneau de réponse "RADIO STAND"
│   │   ├── StartLights.tsx     # Portique de 5 feux (attente)
│   │   ├── SourceModal.tsx     # Modal fiche source
│   │   ├── ConfidenceFlag.tsx  # Drapeau de confiance animé
│   │   ├── CitationButton.tsx  # Bouton de citation
│   │   ├── SafetyCarBanner.tsx # Bandeau mode dégradé
│   │   ├── AbstainedPanel.tsx  # Panneau "JE NE SAIS PAS"
│   │   └── GuidedProcedure.tsx # Procédure guidée plein écran
│   │
│   └── utils/
│       └── procedure.ts        # Extraction des étapes numérotées
│
├── package.json                # Dépendances
├── vite.config.ts              # Configuration Vite
├── tsconfig.json               # Configuration TypeScript
└── index.html                  # Page HTML principale
```

---

## 🎨 DESIGN SYSTEM

### Palette de couleurs

| Élément | Couleur | Code HEX |
|---------|---------|----------|
| Fond principal | Noir très foncé | `#0B0D10` |
| Panneaux | Gris foncé | `#15191F` |
| Bordures | Gris moyen | `#2A3038` |
| Texte principal | Blanc cassé | `#F4F4F2` |
| Texte secondaire | Gris clair | `#A7AFBA` |
| Accent | Orange | `#FF7A00` |
| Succès | Vert | `#22C55E` |
| Avertissement | Jaune | `#FACC15` |
| Erreur | Rouge | `#EF4444` |

### Typographie

- **Titres** : Barlow Condensed 700 italique (uppercase)
- **Texte** : Barlow (police système)

### Thème visuel

**Inspiration** : Stand de pit pendant une course de 24h, de nuit

**Éléments clés** :
- Circuit de course animé
- Voiture de course
- Feux de départ (portique)
- Drapeaux (damier, confiance)

**Style** : Minimaliste, beaucoup de vide, pas de dégradés

---

## 📄 PAGES PRINCIPALES

### 1. PAGE D'ACCUEIL (`Home.tsx`)

**Objectif** : Permettre de poser une première question rapidement.

**Structure** :
- **En-tête** : Logo "ECR PIT ASSISTANT" + 2 selects (véhicule, catégorie)
- **Milieu** : 
  - Gauche : Circuit SVG animé (point orange qui fait le tour)
  - Droite : Titre "PRÊT AU DÉPART ?" + 3 questions rapides cliquables
- **Bas** : Champ de saisie + bouton d'envoi

**Fonctionnalités** :
- Circuit avec animation du point (14 secondes par tour)
- 3 questions prédéfinies cliquables
- Filtres véhicule et catégorie
- Responsive (mobile : une colonne)

**Code important** :
```tsx
// Circuit SVG avec animation
<svg viewBox="20 30 660 290">
  <path d="M90 300 L560 300 ..." stroke="#59626E" />
  <circle r="6" fill="#FF7A00">
    <animateMotion dur="14s" repeatCount="indefinite" />
  </circle>
</svg>
```

---

### 2. PAGE DE CHAT (`Chat.tsx`)

**Objectif** : Afficher la conversation avec l'IA.

**Structure** :
- Messages utilisateur à droite (orange)
- Réponses assistant à gauche (panneau "RADIO STAND")
- Portique de 5 feux pendant l'attente
- Champ de saisie en bas

**Fonctionnalités** :
- Entrée pour envoyer, Maj+Entrée pour saut de ligne
- Défilement automatique
- Gestion des erreurs avec bouton "Réessayer"
- Une question à la fois (pas de spam)

**Code important** :
```tsx
// Envoi d'une question
const sendMessage = async (question: string) => {
  const response = await chat(question, threadId, vehicle, category);
  setMessages((prev) => [...prev, assistantMessage]);
};
```

---

## 🧩 COMPOSANTS CLÉS

### 1. `AnswerPanel.tsx` - Panneau de réponse

**Rôle** : Afficher la réponse de l'IA avec toutes les fonctionnalités.

**Fonctionnalités** :
- ReactMarkdown + remarkGfm (formatage markdown)
- Remplace `[S:id]` par des numéros cliquables `[1]`, `[2]`
- Drapeau de confiance (vert/jaune/rouge)
- Bandeau "MODE SAFETY CAR" si dégradé
- Panneau "JE NE SAIS PAS" si abstention
- Bouton "LANCER LA PROCÉDURE" si ≥ 3 étapes

**Code important** :
```tsx
// Remplacer [S:id] par des numéros
const processedAnswer = response.answer.replace(/\[S:([^\]]+)\]/g, (_, id) => {
  const citation = citationMap.get(id);
  if (citation) {
    usedCitations.push(id);
    return `[${usedCitations.length}]`;
  }
  return "";
});
```

---

### 2. `SourceModal.tsx` - Fiche source

**Rôle** : Afficher les détails d'une citation quand on clique dessus.

**Contenu** :
- Référence du document
- Titre
- Nom du fichier
- Extrait
- Bouton "Ouvrir le document"

**Fermeture** : Croix, Échap ou clic dehors.

---

### 3. `ConfidenceFlag.tsx` - Drapeau de confiance

**Rôle** : Indiquer le niveau de confiance de la réponse.

**3 niveaux** :
- **Vert** : "Confiance élevée"
- **Jaune** : "Confiance moyenne"
- **Rouge** : "Confiance faible, à vérifier"

**Animation** : Le drapeau ondule légèrement (SVG animé).

---

### 4. `GuidedProcedure.tsx` - Procédure guidée

**Rôle** : Guider l'utilisateur étape par étape dans une procédure.

**Fonctionnalités** :
- Plein écran
- Circuit avec point qui avance à chaque étape
- Case à cocher "Étape terminée"
- Boutons Précédent / Suivant
- Écran de fin avec drapeau à damier

**Code important** :
```tsx
// Avancer le point sur le circuit
const pathLength = path.getTotalLength();
const progress = currentStep / (totalSteps - 1);
const point = path.getPointAtLength(pathLength * progress);
dot.setAttribute("cx", String(point.x));
dot.setAttribute("cy", String(point.y));
```

---

### 5. `StartLights.tsx` - Portique de feux

**Rôle** : Indiquer que l'IA recherche une réponse.

**Animation** : 5 feux rouges qui s'allument un par un (450ms entre chaque).

---

## 🔌 API ET TYPES

### `api.ts` - Communication avec le backend

**Mode mock** (actuellement activé) :
- Réponses simulées selon les mots-clés
- "procédure" ou "vidange" → réponse avec 4 étapes
- "tarte" → abstention
- "panne" → mode dégradé
- Autres → réponse simple

**Mode réel** (prêt) :
- POST `/api/chat` avec `{message, thread_id, vehicle, category}`
- Timeout 60 secondes
- Gestion des erreurs (503, timeout, etc.)

**Code important** :
```tsx
export async function chat(
  message: string, 
  threadId: string, 
  vehicle?: string, 
  category?: string
): Promise<ChatResponse> {
  if (USE_MOCK) {
    await wait(2500);
    return mockResponse(message);
  }
  
  const res = await fetch(`${API}/chat`, {
    method: "POST",
    body: JSON.stringify({ message, thread_id: threadId, vehicle, category }),
  });
  
  return (await res.json()) as ChatResponse;
}
```

---

### `types.ts` - Types TypeScript

```tsx
export type Citation = {
  id: string;
  doc_ref: string | null;
  title: string;
  file: string;
  url: string;
  excerpt: string;
  is_image: boolean;
};

export type ChatResponse = {
  answer: string;
  citations: Citation[];
  confidence: "high" | "medium" | "low";
  abstained: boolean;
  degraded?: boolean;
};

export type Message = {
  id: string;
  role: "user" | "assistant";
  text: string;
  response?: ChatResponse;
  error?: boolean;
};
```

---

## 🎯 FONCTIONNALITÉS CLÉS

### 1. **Citations cliquables**
- Les marques `[S:id]` dans la réponse deviennent des numéros `[1]`, `[2]`
- Clic → ouvre la modal "FICHE SOURCE"
- Affiche référence, titre, fichier, extrait

### 2. **Drapeau de confiance**
- Indique la fiabilité de la réponse
- Animation d'ondulation du drapeau

### 3. **Mode dégradé (Safety Car)**
- Si l'IA est indisponible
- Bandeau jaune avec avertissement
- Résultats de recherche bruts

### 4. **Abstention**
- Si l'information n'est pas dans la documentation
- Panneau gris "JE NE SAIS PAS"
- Pas de drapeau de confiance

### 5. **Procédure guidée**
- Si la réponse a ≥ 3 étapes numérotées
- Bouton "LANCER LA PROCÉDURE"
- Mode plein écran avec circuit et progression
- Case à cocher pour chaque étape

---

## 📱 RESPONSIVE

### Desktop (> 900px)
- 2 colonnes : circuit (gauche) + questions (droite)
- Tout tient sur un seul écran (100dvh)
- Pas de scroll

### Mobile (< 900px)
- 1 colonne : circuit en haut, questions en dessous
- Scroll permis
- Champ de saisie fixé en bas

---

## 🚀 TECHNOLOGIES

- **React 18** : Bibliothèque UI
- **TypeScript** : Typage statique
- **Vite** : Build tool rapide
- **Tailwind CSS v4** : Framework CSS utility-first
- **ReactMarkdown** : Rendu markdown
- **remark-gfm** : Support GitHub Flavored Markdown
- **Lucide React** : Icônes
- **Barlow Condensed** : Police pour les titres

---

## 💡 POINTS FORTS À MENTIONNER AU JURY

1. **Design minimaliste** : Pas de surcharge visuelle, beaucoup de vide
2. **Thème cohérent** : Circuit, voiture, feux, drapeaux → univers endurance
3. **Accessibilité** : Animations coupées si `prefers-reduced-motion`
4. **Responsive** : Fonctionne sur mobile et desktop
5. **Gestion des erreurs** : Le site ne plante jamais
6. **Mode mock** : Démo possible sans backend
7. **Procédure guidée** : Innovation pour les mécaniciens en stand
8. **Citations traçables** : Chaque réponse est sourcée
9. **Niveaux de confiance** : L'utilisateur sait quand vérifier
10. **Performance** : Build de 416 KB (127 KB gzippé)

---

## 🔧 COMMENT ÇA MARCHE (FLUX)

1. **Utilisateur pose une question** (accueil ou chat)
2. **App.tsx** change de page → `Chat.tsx`
3. **Chat.tsx** appelle `chat()` de `api.ts`
4. **api.ts** envoie la requête (mock ou réel)
5. **Réponse reçue** → affichée dans `AnswerPanel.tsx`
6. **Citations** → cliquables → `SourceModal.tsx`
7. **Si procédure** → bouton → `GuidedProcedure.tsx`

---

## 📊 MÉTRIQUES DU PROJET

- **Lignes de code** : ~2000 lignes TypeScript/TSX
- **Composants** : 11 composants React
- **Pages** : 2 pages (Accueil, Chat)
- **Taille du build** : 416 KB (127 KB gzippé)
- **Temps de build** : ~1.5 secondes
- **Dépendances** : 154 packages

---

## 🎓 COMPÉTENCES DÉMONTRÉES

### Frontend
- ✅ React 18 avec hooks (useState, useEffect, useRef)
- ✅ TypeScript (types stricts, generics)
- ✅ Composants réutilisables et modulaires
- ✅ Gestion d'état complexe
- ✅ Animations CSS et SVG
- ✅ Responsive design
- ✅ Accessibilité (ARIA, clavier)

### Design
- ✅ Design system cohérent
- ✅ Palette de couleurs professionnelle
- ✅ Typographie hiérarchisée
- ✅ Espacement et alignement soignés
- ✅ Thème visuel original

### Architecture
- ✅ Séparation des responsabilités
- ✅ Composants petits et focalisés
- ✅ Types TypeScript partout
- ✅ Gestion des erreurs robuste
- ✅ Mode mock pour le développement

---

## 🚀 AMÉLIORATIONS FUTURES POSSIBLES

1. **Backend réel** : Connecter à l'API RAG existante
2. **Historique** : Sauvegarder les conversations
3. **Recherche** : Barre de recherche dans l'historique
4. **Export** : Exporter les procédures en PDF
5. **Notifications** : Alertes pour les procédures critiques
6. **Mode hors ligne** : Cache des documents fréquents
7. **Multi-langue** : Support anglais/espagnol
8. **Thèmes** : Mode clair/sombre
9. **Raccourcis clavier** : Navigation rapide
10. **Tests** : Tests unitaires et E2E

---

## 📝 CONCLUSION

ECR Pit Assistant est une application web moderne et performante qui répond aux besoins des mécaniciens d'écurie d'endurance. Le design minimaliste et le thème inspiré des courses endurance en font un outil à la fois professionnel et engageant.

Le projet démontre une maîtrise complète du développement frontend avec React et TypeScript, tout en intégrant des fonctionnalités innovantes comme la procédure guidée et les niveaux de confiance.

---

**Projet réalisé dans le cadre du Hackathon ISEN 2026**

**Auteur** : [Ton nom]

**Date** : Décembre 2026