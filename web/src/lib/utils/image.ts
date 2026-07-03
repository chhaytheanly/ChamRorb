export function getImageUrl(imagePath: string): string {

  if (imagePath.startsWith("http://") || imagePath.startsWith("https://")) {
    return imagePath; 
  }
  return `/images/${imagePath}`;
}