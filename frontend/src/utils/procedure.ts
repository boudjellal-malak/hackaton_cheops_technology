/**
 * Extrait les étapes numérotées d'une réponse markdown.
 * Retourne un tableau vide si moins de 3 étapes sont trouvées.
 */
export function extractSteps(answer: string): string[] {
  const lines = answer.split("\n");
  const steps: string[] = [];

  for (const line of lines) {
    const match = line.match(/^\d+\.\s+(.+)$/);
    if (match) {
      steps.push(match[1].trim());
    }
  }

  return steps.length >= 3 ? steps : [];
}