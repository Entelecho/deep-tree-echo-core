"""Tests for autonomy cycle management."""

import pytest
from echogenesis.core.echo import Echo
from echogenesis.lifecycle.autonomy_cycle import AutonomyCycle, CyclePhase


class TestAutonomyCycle:
    """Test cases for AutonomyCycle."""
    
    def test_cycle_creation(self) -> None:
        """Test creating an AutonomyCycle manager."""
        cycle = AutonomyCycle()
        assert not cycle.is_active
        assert cycle.current_phase == CyclePhase.DORMANT
        assert cycle.cycle_count == 0
    
    def test_begin_cycle(self) -> None:
        """Test beginning a new cycle."""
        cycle = AutonomyCycle()
        
        cycle_id = cycle.begin_cycle()
        
        assert cycle.is_active
        assert cycle.current_phase == CyclePhase.AWAKENING
        assert cycle_id is not None
    
    def test_cannot_begin_while_active(self) -> None:
        """Test that beginning a cycle while active raises error."""
        cycle = AutonomyCycle()
        cycle.begin_cycle()
        
        with pytest.raises(RuntimeError, match="already active"):
            cycle.begin_cycle()
    
    def test_advance_phase(self) -> None:
        """Test advancing through phases."""
        cycle = AutonomyCycle()
        cycle.begin_cycle()
        
        assert cycle.current_phase == CyclePhase.AWAKENING
        
        cycle.advance_phase()
        assert cycle.current_phase == CyclePhase.ORIENTATION
        
        cycle.advance_phase()
        assert cycle.current_phase == CyclePhase.ACTIVE
        
        cycle.advance_phase()
        assert cycle.current_phase == CyclePhase.REFLECTION
        
        cycle.advance_phase()
        assert cycle.current_phase == CyclePhase.QUIESCENCE
    
    def test_end_cycle(self) -> None:
        """Test ending a cycle."""
        echo = Echo()
        echo.update_coherence(0.3)
        
        cycle = AutonomyCycle(echo)
        cycle.begin_cycle()
        
        # Advance to reflection
        for _ in range(3):
            cycle.advance_phase()
        
        echo.update_coherence(0.1)  # Coherence increased
        
        record = cycle.end_cycle()
        
        assert not cycle.is_active
        assert cycle.current_phase == CyclePhase.DORMANT
        assert cycle.cycle_count == 1
        assert record.starting_coherence == 0.3
        assert record.ending_coherence == 0.4
        assert record.coherence_delta == pytest.approx(0.1)
    
    def test_cycle_metrics(self) -> None:
        """Test cycle metrics tracking."""
        cycle = AutonomyCycle()
        cycle.begin_cycle()
        
        cycle.record_event_processed(5)
        cycle.record_reflection(2)
        cycle.record_insight(1)
        
        record = cycle.end_cycle()
        
        assert record.events_processed == 5
        assert record.reflections_generated == 2
        assert record.insights_generated == 1
    
    def test_serialization(self) -> None:
        """Test cycle manager serialization."""
        cycle = AutonomyCycle()
        cycle.begin_cycle()
        cycle.end_cycle()
        
        data = cycle.to_dict()
        restored = AutonomyCycle.from_dict(data)
        
        assert restored.cycle_count == 1
        assert len(restored.get_recent_cycles()) == 1
