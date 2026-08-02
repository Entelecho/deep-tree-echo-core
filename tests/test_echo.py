"""Tests for the Echo core entity."""

import pytest
from echogenesis.core.echo import Echo, EchoState, Stage


class TestEcho:
    """Test cases for the Echo class."""
    
    def test_echo_creation(self) -> None:
        """Test creating an Echo instance."""
        echo = Echo()
        assert echo.echo_id is not None
        assert echo.stage == Stage.SEED
        assert echo.coherence_score == 0.0
    
    def test_echo_with_custom_id(self) -> None:
        """Test creating an Echo with a custom ID."""
        echo = Echo(echo_id="test-echo-123")
        assert echo.echo_id == "test-echo-123"
    
    def test_echo_coherence_update(self) -> None:
        """Test coherence updates are bounded."""
        echo = Echo()
        
        # Positive update
        echo.update_coherence(0.5)
        assert echo.coherence_score == 0.5
        
        # Can't exceed 1.0
        echo.update_coherence(0.7)
        assert echo.coherence_score == 1.0
        
        # Negative update
        echo.update_coherence(-0.3)
        assert echo.coherence_score == pytest.approx(0.7)
        
        # Can't go below 0.0
        echo.update_coherence(-1.0)
        assert echo.coherence_score == 0.0
    
    def test_stage_advancement_requires_coherence(self) -> None:
        """Test that stage advancement requires sufficient coherence."""
        echo = Echo()
        
        # Can't advance without coherence
        can_advance, reason = echo.can_advance_stage()
        assert not can_advance
        assert "Coherence" in reason
    
    def test_stage_advancement_with_coherence(self) -> None:
        """Test stage advancement with sufficient coherence."""
        echo = Echo()
        echo.update_coherence(0.25)  # Above 0.2 threshold
        
        can_advance, _ = echo.can_advance_stage()
        assert can_advance
        
        # Advance stage
        assert echo.advance_stage() is True
        assert echo.stage == Stage.SAPLING
    
    def test_state_capture_and_restore(self) -> None:
        """Test state serialization and restoration."""
        echo = Echo(echo_id="state-test")
        echo.update_coherence(0.5)
        
        # Capture state
        state = echo.get_state()
        assert state.echo_id == "state-test"
        assert state.coherence_score == 0.5
        assert state.stage == Stage.SEED
        
        # Restore to new Echo
        new_echo = Echo(echo_id="state-test")
        new_echo.restore_state(state)
        assert new_echo.coherence_score == 0.5


class TestEchoState:
    """Test cases for EchoState serialization."""
    
    def test_state_serialization(self) -> None:
        """Test state to_dict and from_dict."""
        from datetime import datetime, timezone
        
        state = EchoState(
            echo_id="test-123",
            stage=Stage.ADULT,
            coherence_score=0.85,
            timestamp=datetime.now(timezone.utc),
            memory_hash="abc123",
            metadata={"test": "value"},
        )
        
        data = state.to_dict()
        restored = EchoState.from_dict(data)
        
        assert restored.echo_id == state.echo_id
        assert restored.stage == state.stage
        assert restored.coherence_score == state.coherence_score
        assert restored.metadata["test"] == "value"
