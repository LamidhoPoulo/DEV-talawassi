import React, { useState } from 'react';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { categories } from '../data/mockData';
import * as Icons from 'lucide-react';

const CategoryFilter = ({ selectedCategories, onCategoryChange }) => {
  const [showAll, setShowAll] = useState(false);
  
  const displayCategories = showAll ? categories : categories.slice(0, 6);

  return (
    <div className="sticky top-16 bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-800 z-30">
      <div className="p-4">
        <div className="flex items-center justify-between mb-3">
          <h3 className="font-semibold text-gray-900 dark:text-white">
            Explorer par matière
          </h3>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setShowAll(!showAll)}
            className="text-blue-600 hover:text-blue-700"
          >
            {showAll ? 'Moins' : 'Plus'}
          </Button>
        </div>
        
        <div className="flex flex-wrap gap-2">
          <Badge
            variant={selectedCategories.length === 0 ? "default" : "outline"}
            className={`cursor-pointer transition-all ${
              selectedCategories.length === 0 
                ? 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white' 
                : 'hover:bg-gray-100 dark:hover:bg-gray-800'
            }`}
            onClick={() => onCategoryChange([])}
          >
            Tout
          </Badge>
          
          {displayCategories.map((category) => {
            const IconComponent = Icons[category.icon] || Icons.BookOpen;
            const isSelected = selectedCategories.includes(category.name);
            
            return (
              <Badge
                key={category.name}
                variant={isSelected ? "default" : "outline"}
                className={`cursor-pointer transition-all flex items-center space-x-1 ${
                  isSelected 
                    ? 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white' 
                    : 'hover:bg-gray-100 dark:hover:bg-gray-800'
                }`}
                onClick={() => {
                  if (isSelected) {
                    onCategoryChange(selectedCategories.filter(c => c !== category.name));
                  } else {
                    onCategoryChange([...selectedCategories, category.name]);
                  }
                }}
              >
                <IconComponent className="h-3 w-3" />
                <span>{category.name}</span>
              </Badge>
            );
          })}
        </div>
        
        {selectedCategories.length > 0 && (
          <div className="mt-2 text-sm text-gray-600 dark:text-gray-400">
            {selectedCategories.length} matière{selectedCategories.length > 1 ? 's' : ''} sélectionnée{selectedCategories.length > 1 ? 's' : ''}
          </div>
        )}
      </div>
    </div>
  );
};

export default CategoryFilter;